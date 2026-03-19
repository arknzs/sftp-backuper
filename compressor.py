from pathlib import Path
from zipfile import ZipFile


def get_files_list(root):
    return [f for f in root.rglob('*') if f.is_file()]


def artchivator(save_path, file_list, root):
    with ZipFile(save_path, 'w') as zip:
        for file in file_list:
            zip.write(file, file.relative_to(root))



def make_archive(src_dir, zip_file_name):
    src_dir = Path(src_dir)
    src_dir.parent.mkdir(parents=True, exist_ok=True)
    archived_file = Path.cwd().joinpath(zip_file_name).with_suffix('.zip')
    all_files = get_files_list(src_dir)
    artchivator(archived_file, all_files, src_dir)
    print('Compressing {}'.format(archived_file))