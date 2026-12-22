p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\RelicServiceImpl.java"
s = open(p, encoding="utf-8").read()

# import
s = s.replace("import com.luoyang.museum.entity.Relic;",
              "import com.luoyang.museum.entity.DailyRelic;\nimport com.luoyang.museum.entity.Relic;", 1)
s = s.replace("import com.luoyang.museum.mapper.RelicColorMapper;",
              "import com.luoyang.museum.mapper.DailyRelicMapper;\nimport com.luoyang.museum.mapper.RelicColorMapper;", 1)

# 注入
s = s.replace("    private final RelicColorMapper relicColorMapper;",
              "    private final RelicColorMapper relicColorMapper;\n    private final DailyRelicMapper dailyRelicMapper;", 1)

# 替换 daily()
start = s.index("    @Override\n    public RelicDetailVO daily() {")
end = s.index("    @Override\n    public List<RelicListVO> featured(")
new_method = '''    @Override
    public RelicDetailVO daily() {
        LocalDate today = LocalDate.now();

        // 1) 当天已锁定，且文物仍上架：直接返回，不再受上架总数变化影响
        DailyRelic locked = dailyRelicMapper.selectById(today);
        if (locked != null) {
            Relic relic = relicMapper.selectById(locked.getRelicId());
            if (relic != null && Integer.valueOf(1).equals(relic.getStatus())) {
                return detail(relic.getId());
            }
        }

        // 2) 未锁定，或锁定的那件已下架 / 删除：重新挑一件并锁定
        List<Relic> pool = relicMapper.selectList(Wrappers.<Relic>lambdaQuery()
                .eq(Relic::getStatus, 1)
                .orderByAsc(Relic::getId));
        if (pool.isEmpty()) {
            return null;
        }

        // 用日期做种子挑一件，保证首次选定是"随机但可复现"的
        long seed = today.toEpochDay();
        int idx = (int) Math.floorMod(seed * 2654435761L, pool.size());
        Long chosenId = pool.get(idx).getId();

        // 先删后插，避免日期主键做 update 时的兼容问题
        dailyRelicMapper.deleteById(today);
        DailyRelic record = new DailyRelic();
        record.setStatDate(today);
        record.setRelicId(chosenId);
        dailyRelicMapper.insert(record);

        return detail(chosenId);
    }

'''
s = s[:start] + new_method + s[end:]

open(p, "w", encoding="utf-8", newline="").write(s)
print("daily() 已改为当天锁定")