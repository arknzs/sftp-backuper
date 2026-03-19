import datetime
import os
import stat
import tempfile
from pathlib import Path

import paramiko
from dotenv import load_dotenv

from compressor import make_archive

load_dotenv()

hostname = os.getenv("HOST")
username = os.getenv("LOGIN")
password = os.getenv("PASSWORD")

remote_dir = "world"
port = 2050


def iteration(client, remote_dir):

    items = client.listdir(remote_dir)
    items_attrs = {x.filename: x for x in client.listdir_attr(remote_dir)}

    for item in items:
        file_attr = items_attrs[item]
        is_dir = stat.S_ISDIR(file_attr.st_mode)
        full_path = f"{remote_dir}/{item}"
        if is_dir:
            yield from iteration(client, full_path)
        else:
            yield full_path



def download_file(save_dir: str, client, remote_root_dir):
    for file in iteration(client, remote_root_dir):
        local_path = Path(save_dir, file)
        local_path.parent.mkdir(parents=True, exist_ok=True)
        print('Downloading', file)
        if local_path.exists():
            local_path.unlink()
        client.get(file, local_path.as_posix())


def main():
    print("Connecting to {}:{}".format(hostname, username))
    SSH_Client = paramiko.SSHClient()
    SSH_Client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    SSH_Client.connect(hostname=hostname,
                       port=port,
                       username=username,
                       password=password,
                       look_for_keys=False)

    sftp_client = SSH_Client.open_sftp()
    print("Connection successfully established ... ")
    local_temp = tempfile.mkdtemp()
    download_file(local_temp, sftp_client, remote_dir)
    backup_name = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M")
    make_archive(local_temp, backup_name)



if __name__ == '__main__':
    main()