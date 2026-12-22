import os, shutil
src = r'D:\毕业设计\frontend\dist'
dst = r'D:\毕业设计\backend\src\main\resources\static'
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src, dst)
print('已更新 static，文件数', sum(len(f) for _,_,f in os.walk(dst)))