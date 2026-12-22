# -*- coding: utf-8 -*-
p = r'D:\毕业设计\frontend\src\views\HomeView.vue'
s = open(p, encoding='utf-8').read()
s = s.replace('<img src="/uploads/43-石辟邪.png" alt="东汉石辟邪" />',
              '<img :src="heroImage" alt="东汉石辟邪" />')
s = s.replace("const featured = ref([])",
              "const heroImage = '/uploads/43-石辟邪.png'\nconst featured = ref([])")
open(p, 'w', encoding='utf-8', newline='').write(s)
print('HomeView 已改为动态绑定图片')