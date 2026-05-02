import os
import sys
import shutil
import pathlib
import json

print("")
print("Project by luckyluc300, ask on discord if any issues")
print("You are free to distribute this project") #Just don't delete these lines
print("")

project_path = pathlib.Path(__file__).resolve().parent #gets the path origin
sys.path.insert(0, str(project_path))

base_textures = project_path / "Base_textures"
dark_textures = project_path / "Dark textures"
json_file = project_path / "config.json"

local_app = pathlib.Path(os.environ["LOCALAPPDATA"])

supported_launchers = { #supported launchers with their respective path
    "roblox" : local_app / "Roblox" / "Versions",
    "bloxstrap" : local_app / "Bloxstrap" / "Versions",
    "fishstrap" : local_app / "Fishstrap" / "Versions"
}

data = { #base data inserted into the json if it's absent
    "launcher_type" : "",
    "debug_on_next_launch" : False,
    "first_launch" : True,
    "toggle_mode" : False,
    "project_version" : 1.0,
    "last_launch_failed" : False,
    "dark_enabled" : False
}

if not os.path.exists(json_file):
    with open(json_file, "w") as f:
        json.dump(data, f, indent=4)
else:
    with open(json_file, "r") as f:
        data = json.load(f)

def get_dark_textures():
    import zipfile
    import importlib
    try:
        importlib.import_module("requests")
    except ImportError:
        import subprocess
        print("loading libs...")
        subprocess.run([
            sys.executable, "-m",
            "pip", "install", "requests"
        ])
        import requests


    os.mkdir(base_textures)

    print("Downloading Dark Textures from github...")

    url = "https://github.com/shourya-fx/Rivals-dark-texture/releases/download/texture/Dark-textures.zip" #the url of the git providing the dark textures

    response = requests.get(url) #downloading from this url
    response.raise_for_status() #throw an error if something has gone wrong

    zip_path = project_path / "temp.zip"

    with open(zip_path, "wb") as f:
        f.write(response.content) #write the downloaded content in a temp.zip file


    print("Extracting Dark Textures...")

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(project_path) #unzips the temp.zip to get the Dark textures folder

    macosx_path = project_path / "__MACOSX"

    print("Downloading normal textures from github...")

    url_2 = "https://raw.githubusercontent.com/Luckyluc300/base_textures/main/Base_textures.zip"

    response = requests.get(url_2)
    response.raise_for_status()
    second_zip_path = project_path / "temp2.zip"
    with open(second_zip_path, "wb") as f:
        f.write(response.content)

    print("Extracting normal textures...")
    with zipfile.ZipFile(second_zip_path, "r") as zip_ref:
        zip_ref.extractall(base_textures)


    print("Cleanup...")

    os.remove(second_zip_path)  #deletes the original zip files
    os.remove(zip_path)

    shutil.rmtree(macosx_path)  #deletes unused file


    print("Installation done !")

def first_startup_config(): #only launches on fist start, for the user to specify some info
    import tkinter as tk

    window = tk.Tk() # initialise the graphic interface
    window.geometry("400x300")
    window.title("first startup config")  # sets the title of the interface

    def confirm(): #function to close the graphic interface
        data["launcher_type"] = str(launcher_type.get(launcher_type.curselection()))
        window.destroy()

    text = tk.Label(window, text="Please select your launcher type (select roblox if you don't understand) :")
    text.pack()

    launcher_type = tk.Listbox(window, height=len(supported_launchers))
    for launcher in supported_launchers.keys():
        launcher_type.insert(tk.END, launcher)
    launcher_type.pack()

    button = tk.Button(window, text="Confirm", command=confirm)
    button.pack()

    window.mainloop()


    data["first_launch"] = False

    with open(json_file, "w") as f:
        json.dump(data, f, indent=4)

def ask_for_mode():
    print("")
    res = input("Do you wish to enable dark textures (y/n): ").upper()

    if res == "Y":
        print("Enabling Dark Textures...")
        put_folder(dark_textures)

    elif res == "N":
        print("Disabling Dark Textures...")
        put_folder(base_textures)

    else:
        print("Invalid input, please try again")
        ask_for_mode()

def put_folder(base_folder: pathlib.Path):

    launcher_path = pathlib.Path(supported_launchers[data["launcher_type"]]) #gets the path of the launcher used)

    print(f"Selecting current version among {launcher_path.iterdir()}")

    folders = [f for f in launcher_path.iterdir() if f.is_dir()]
    if not folders:
        raise EnvironmentError("No game folder found, are you sure you selected the correct launcher type ? (if not try deleting the config file and launching again)")
    last_version = max(folders, key=lambda f: f.stat().st_mtime)

    texture_folder = last_version / "PlatformContent" / "pc" / "textures"

    for item in texture_folder.iterdir(): #clears the roblox texture folder
        if item.is_dir():
            shutil.rmtree(item)
        elif item.is_file():
            item.unlink()

    for item in base_folder.iterdir():
        if item.is_file():
            shutil.copy2(item, texture_folder / item.name)
        elif item.is_dir():
            shutil.copytree(item, texture_folder / item.name)

    print("Textures successfully installed !")


if __name__ == "__main__":
    try :
        if data["first_launch"] == True:
            first_startup_config()

        if not os.path.exists(dark_textures):
            get_dark_textures()
        else :
            print("Dark textures already installed")

        ask_for_mode()
        print("")
        input("Press enter to exit...")

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Exception has occurred : {e}")
        input("Press enter to exit...")
