p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\UserController.java"
s = open(p, encoding="utf-8").read()
NL = chr(10)

if "recommend" in s:
    print("已存在")
else:
    s = s.replace("import com.luoyang.museum.common.PageResult;",
                  "import com.luoyang.museum.common.PageResult;" + NL +
                  "import com.luoyang.museum.dto.BehaviorDTO;", 1)
    s = s.replace("import com.luoyang.museum.service.FavoriteService;",
                  "import com.luoyang.museum.service.FavoriteService;" + NL +
                  "import com.luoyang.museum.service.RecommendService;", 1)
    s = s.replace("import java.util.Map;", "import java.util.List;" + NL + "import java.util.Map;", 1)
    s = s.replace("    private final FavoriteService favoriteService;",
                  "    private final FavoriteService favoriteService;" + NL +
                  "    private final RecommendService recommendService;", 1)

    methods = '''
    @Operation(summary = "记录行为", description = "浏览 / 搜索筛选埋点")
    @PostMapping("/behavior")
    public Result<Void> behavior(@RequestAttribute("userId") Long userId,
                                 @Valid @RequestBody BehaviorDTO dto) {
        recommendService.record(userId, dto);
        return Result.ok();
    }

    @Operation(summary = "猜你喜欢", description = "按行为偏好推荐未看过的文物")
    @GetMapping("/recommend")
    public Result<List<RelicListVO>> recommend(@RequestAttribute("userId") Long userId,
                                               @RequestParam(defaultValue = "6") int limit) {
        return Result.ok(recommendService.recommend(userId, limit));
    }

'''
    marker = '    @Operation(summary = "当前用户信息")'
    assert marker in s
    s = s.replace(marker, methods + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("UserController 已加行为与推荐接口")