import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from batchfiles_rename_tool.core.file_operator import copy_file2specific_path, collect_subfolders, collect_folder_content
from batchfiles_rename_tool.utils.string_utils import generate_random_string

class MainWindow(tk.Frame):
	def __init__(self, master):
		super().__init__(master)
		self.master = master

		# 初始化需要保持状态的变量
		self.dest_direct = ""  			# 目的地址
		self.auto_process_direct =  ""	# 自动处理文件夹地址
		self.prefix_name_template = ""	# 前缀名
		self.name_template = ""  		# 文件名模板
		self.start_number = 1  			# 起始编号

		# 组件初始化为None
		self.auto_process_path_entry = None 	# 显示自动处理文件夹路径文本框
		self.dest_path_entry = None		# 显示目标路径文本框
		self.number_spinbox = None		# 仅能输入数字的组件

		# 输入文件名称组件
		self.name_template_entry = None
		self.prefix_name_entry = None

		# 内容组件
		self.context_menu = None
		self.file_list_frame = None
		self.file_listbox = None

		master.title("批量文件重命名工具")
		master.geometry("800x600")
		self.selected_files = []
		self.string_buffer = []

		# 主界面组件
		self.create_widgets()

	def create_widgets(self):
		# 顶部标题
		label = ttk.Label(self.master, text="欢迎使用批量文件重命名工具")
		label.pack(pady=20)

		# 创建主框架
		main_frame = ttk.Frame(self.master)
		main_frame.pack(fill="both", expand=True, padx=20, pady=10)

		# 创建按钮框架 & 内容框架
		button_frame = ttk.Frame(main_frame)
		content_frame = ttk.Frame(main_frame)

		button_frame.pack(side='top', fill='x', expand=False, padx=20)
		content_frame.pack(side='bottom', fill='both', expand=True, padx=20)

		# 文件选择按钮
		select_button = ttk.Button(button_frame, text="选择文件", command=self.select_files)
		select_button.pack(side='left', padx=(20, 5), pady=10)

		# 路径选择按钮
		dest_select_button = ttk.Button(button_frame, text="选择目标文件夹", command=self.select_dest_folder)
		dest_select_button.pack(side='left',padx=(5, 20), pady=10)

		# 自动批量重命名文件夹选择按钮
		auto_process_select_button = ttk.Button(button_frame, text="自动批量处理文件夹选择", command=self.select_auto_process_folder)
		auto_process_select_button.pack(side="left", padx=(5,20), pady=10)

		# 清空已选择文件按钮
		clear_button = ttk.Button(button_frame, text="清空", command=self.clear_selected_files)
		clear_button.pack(side='left', pady=10)

		# 开始复制按钮
		trigger_button = ttk.Button(button_frame, text="开始重命名", command=self.start_rename)
		trigger_button.pack(side='right', padx=10, pady=10),

		# 左侧文件列表区域
		self.file_list_frame = ttk.LabelFrame(content_frame, text="已选文件")
		self.file_list_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

		# 文件列表区域
		self.file_listbox = tk.Listbox(self.file_list_frame)

		# 绑定点击事件
		self.file_listbox.bind('<Button-1>', self.toggle_selection)

		# 添加水平滚动条
		scrollbar_x = ttk.Scrollbar(self.file_list_frame, orient="horizontal", command=self.file_listbox.xview)
		self.file_listbox.configure(xscrollcommand=scrollbar_x.set)

		# 绑定鼠标悬停事件
		self.file_listbox.bind('<Motion>', self.show_tooltip)
		# 绑定右键菜单
		self.file_listbox.bind('<Button-3>', self.show_context_menu)

		scrollbar_x.pack(side="bottom", fill="x")
		self.file_listbox.pack(fill="both", expand=True, padx=10, pady=10)

		# 创建右键菜单
		self.context_menu = tk.Menu(self.master, tearoff=0)
		self.context_menu.add_command(label="复制路径", command=self.copy_file_path)

		# 右侧重命名配置区域
		rename_frame = ttk.LabelFrame(content_frame, text="重命名设置", width=300)
		rename_frame.pack(side="right", fill="y", padx=5, pady=5)

		# 修改目标路径显示为文本框
		ttk.Label(rename_frame, text="目标路径:").pack(anchor="w", padx=10, pady=(10, 0))
		self.dest_path_entry = ttk.Entry(rename_frame)
		self.dest_path_entry.pack(fill="x", padx=10, pady=(0, 10))
		# 添加tooltip功能
		self.dest_path_entry.tooltip = None
		self.dest_path_entry.bind("<Enter>", self.show_dest_path_tooltip)
		self.dest_path_entry.bind("<Leave>", self.hide_dest_path_tooltip)

		# 自动处理文件夹路径内容
		ttk.Label(rename_frame, text="自动处理文件夹路径:").pack(anchor="w", padx=10, pady=(10, 0))
		self.auto_process_path_entry = ttk.Entry(rename_frame)
		self.auto_process_path_entry.pack(fill="x", padx=10, pady=(0, 10))
		# 添加tooltip功能
		self.auto_process_path_entry.tooltip = None
		self.auto_process_path_entry.bind("<Enter>", self.show_dest_path_tooltip)
		self.auto_process_path_entry.bind("<Leave>", self.hide_dest_path_tooltip)

		# 起始编号
		ttk.Label(rename_frame, text="起始编号:").pack(anchor="w", padx=10, pady=(10, 0))
		self.number_spinbox = ttk.Spinbox(rename_frame, from_=1, to=100)
		self.number_spinbox.pack(fill="x", padx=10, pady=(0, 10))
		self.number_spinbox.set(1)

		# 前缀名
		ttk.Label(rename_frame, text="前缀名模板:").pack(anchor="w", padx=10, pady=(10, 0))
		self.prefix_name_entry = ttk.Entry(rename_frame)
		self.prefix_name_entry.pack(fill="x", padx=10, pady=(0, 10))

		# 文件名模板
		ttk.Label(rename_frame, text="文件名模板:").pack(anchor="w", padx=10, pady=(10, 0))
		self.name_template_entry = ttk.Entry(rename_frame)
		self.name_template_entry.pack(fill="x", padx=10, pady=(0, 10))

	def clear_selected_files(self):
		self.file_listbox.delete(0, tk.END)
		self.selected_files.clear()

	def start_rename(self):
		# 获取文本框中的信息
		self.dest_direct = self.dest_path_entry.get()
		self.auto_process_direct = self.auto_process_path_entry.get()
		self.start_number = int(self.number_spinbox.get())
		self.prefix_name_template = self.prefix_name_entry.get()
		self.name_template = self.name_template_entry.get()

		if not self.auto_process_direct:
			# 当自动处理文件夹路径中没有内容
			# 表示没有选中自动处理文件夹，此时应当采取普通的方式对所选中文件进行重命名

			if self.name_template == "*":
				# 当文件名中的符号是 * 时，采用随机产生的字符串作为复制结果的名称
				self.name_template = generate_random_string(length=5)

			for file_path in self.selected_files:
				# 还需要在最开始拿到复制文件的后缀名
				extension = os.path.splitext(file_path)[1].lower()

				# 需要对编号进行修改，其余部分可以先组成一个整体
				new_file_name = f"{self.prefix_name_template}_{self.name_template}_{str(self.start_number).zfill(4)}{extension}"
				# new_file_name = self.prefix_name_template + '_' + self.name_template + '_' +  + extension
				dest_path = os.path.join(self.dest_direct, new_file_name)
				copy_file2specific_path(file_path, dest_path)

				self.start_number += 1

			# messagebox.showinfo("成功", "已完成文件重命名")

			# 在完成复制后，直接将列表清空
			self.file_listbox.delete(0, tk.END)
			self.selected_files.clear()

		else:
			# 在有选中的时候就应该采取特殊的遍历方式进行重命名操作

			# 获取所有路径下的子目录
			subfolder_paths = collect_subfolders(self.auto_process_direct)

			for subfolder in subfolder_paths:
				file_content = collect_folder_content(subfolder)
				self.start_number = 1

				# 给每个文件夹下的文件单独生成一段随机名称
				self.name_template = generate_random_string(length=8)
				for file_path in file_content:
					extension = os.path.splitext(file_path)[1].lower()

					new_file_name = f"{self.prefix_name_template}_{self.name_template}_{str(self.start_number).zfill(4)}{extension}"

					dest_path = os.path.join(self.dest_direct, new_file_name)
					copy_file2specific_path(file_path, dest_path)

					self.start_number += 1


	def select_files(self):
		"""
		self.selected_files存储的是文件路径的数组（列表）。具体分析如下：

		1 filedialog.askopenfilenames()返回一个包含所选文件完整路径的元组
		2 list(files)将这个元组转换为列表并赋值给self.selected_files
		3 在update_file_list方法中，通过循环将每个文件路径插入到Listbox组件中
		"""
		files = filedialog.askopenfilenames(title="选择要重命名的文件")
		if files:
			self.selected_files = list(files)
			self.update_file_list()

	def update_file_list(self):
		self.file_listbox.delete(0, tk.END)
		for file in self.selected_files:
			self.file_listbox.insert(tk.END, file)

	def show_tooltip(self, event):
		index = self.file_listbox.nearest(event.y)
		if index >= 0:
			tooltip_text = self.selected_files[index]
			self.file_listbox.tooltip = tk.Toplevel(self.master)
			self.file_listbox.tooltip.wm_overrideredirect(True)
			label = tk.Label(self.file_listbox.tooltip, text=tooltip_text,
							 background="#ffffe0", relief="solid", borderwidth=1)
			label.pack()
			self.file_listbox.tooltip.after(3000, self.file_listbox.tooltip.destroy)


	def show_context_menu(self, event):
		# 检查是否有选中项
		if not self.file_listbox.curselection():
			# 如果没有选中项，设置选中当前右键点击的项
			index = self.file_listbox.nearest(event.y)
			if index >= 0:
				self.file_listbox.selection_clear(0, tk.END)
				self.file_listbox.selection_set(index)
				self.file_listbox.activate(index)

		# 只有在有选中项时才显示菜单
		if self.file_listbox.curselection():
			try:
				self.context_menu.tk_popup(event.x_root, event.y_root)
			finally:
				self.context_menu.grab_release()

	def copy_file_path(self):
		selection = self.file_listbox.curselection()
		if selection:
			file_path = self.selected_files[selection[0]]
			self.master.clipboard_clear()
			self.master.clipboard_append(file_path)
			messagebox.showinfo("成功", "文件路径已复制到剪贴板")
			
	def toggle_selection(self, event):
		# 获取点击位置的索引
		index = self.file_listbox.nearest(event.y)
		if index >= 0:
			# 检查是否被选中
			if index in self.file_listbox.curselection():
				# 若已选中，取消选中
				self.file_listbox.selection_clear(index)
			else:
				# 若未被选中，则选中该项
				self.file_listbox.selection_set(index)

	def select_auto_process_folder(self):
		folder_path = filedialog.askdirectory()
		if folder_path:
			self.auto_process_path_entry.delete(0, tk.END)
			self.auto_process_path_entry.insert(0, folder_path)

	def select_dest_folder(self):
		folder_path = filedialog.askdirectory()
		if folder_path:
			self.dest_path_entry.delete(0, tk.END)	# 清空目标路径输入框
			self.dest_path_entry.insert(0, folder_path)	# 将选中的文件夹路径

	def show_auto_process_path_tooltip(self, event):
		if not getattr(self.dest_path_entry, 'tooltip', None):
			self.auto_process_path_entry.tooltip = tk.Toplevel(self.dest_path_entry)
			self.auto_process_path_entry.tooltip.wm_overrideredirect(True)

			# 获取鼠标位置
			x = event.x_root + 10
			y = event.y_root + 10

			# 确保Tooltip不会超出屏幕
			screen_width = self.master.winfo_screenwidth()
			screen_height = self.master.winfo_screenheight()

			if x + 300 > screen_width:
				x = screen_width - 300
			if y + 50 > screen_height:
				y = screen_height - 50

			self.auto_process_path_entry.tooltip.wm_geometry(f"+{x}+{y}")

			label = tk.Label(self.auto_process_path_entry.tooltip, text=self.auto_process_path_entry.get(),
							 background="#ffffe0", relief="solid", borderwidth=1)
			label.pack()

	def show_dest_path_tooltip(self, event):
		if not getattr(self.dest_path_entry, 'tooltip', None):
			self.dest_path_entry.tooltip = tk.Toplevel(self.dest_path_entry)
			self.dest_path_entry.tooltip.wm_overrideredirect(True)

			# 获取鼠标位置
			x = event.x_root + 10
			y = event.y_root + 10

			# 确保Tooltip不会超出屏幕
			screen_width = self.master.winfo_screenwidth()
			screen_height = self.master.winfo_screenheight()

			if x + 300 > screen_width:
				x = screen_width - 300
			if y + 50 > screen_height:
				y = screen_height - 50

			self.dest_path_entry.tooltip.wm_geometry(f"+{x}+{y}")

			label = tk.Label(self.dest_path_entry.tooltip, text=self.dest_path_entry.get(),
							 background="#ffffe0", relief="solid", borderwidth=1)
			label.pack()

	def hide_dest_path_tooltip(self, event):
		if hasattr(self.dest_path_entry, 'tooltip') and self.dest_path_entry.tooltip:
			self.dest_path_entry.tooltip.destroy()
			self.dest_path_entry.tooltip = None

def run_gui():
	root = tk.Tk()
	app = MainWindow(root)
	root.mainloop()


if __name__ == "__main__":
	run_gui()
