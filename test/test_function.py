from batchfiles_rename_tool.core.file_operator import collect_folder_content

if __name__ == '__main__':
	test_file_path = "F:\\Manga\\同人志\\6489-[ie研究室 (ie)]／[@_raarami_]／[ie]\\带剧情\\(C105) 勇者と姫とお母様!？[lawelss个人重嵌] [無修正]"

	file_content = collect_folder_content(test_file_path)

	print(file_content)