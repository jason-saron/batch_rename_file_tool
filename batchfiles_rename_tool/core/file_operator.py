import os

def copy_file2specific_path(file_path, dest_path):
    import shutil

    # 执行复制+重命名
    shutil.copy2(file_path, dest_path)  # copy2会保留元数据
    return dest_path  # 返回新文件路径

def collect_subfolders(root_folder):
    """收集所有子文件夹路径"""
    subfolders = []
    for root, dirs, files in os.walk(root_folder):
        for dir_name in dirs:
            subfolder_path = os.path.join(root, dir_name)
            subfolders.append(subfolder_path)
    return subfolders

def collect_folder_content(folder_path):
    """收集指定文件夹中的所有文件 (不具备向下循环遍历的功能)"""
    folder_content = []
    for root, dirs, files in os.walk(folder_path):
        for file_name in files:
            file_path = os.path.join(root, file_name)
            folder_content.append(file_path)
    return folder_content

