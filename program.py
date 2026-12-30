from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import exiftool
import calendar
import filecmp
import shutil
import os

root = tk.Tk()
root.title("Photo Sorter")

source = tk.StringVar()
dest = tk.StringVar()

# Options
# output_dir = ".\\Picture Master"
# cachefile = f"{Path(output_dir).stem}-cache.csv"

# Update environment variable to include exiftool in PATH
exiftool_dir = r".\bin\exiftool-6.99\exiftool-13.71_64"
os.environ["PATH"] = exiftool_dir + os.pathsep + os.environ.get("PATH", "")

# df_data = Read_File()



def read_metadata(src_dir):
    exts = {".jpg", ".jpeg", ".png", ".tiff", ".heic", ".mp4", ".cr2", ".cr3", ".arw", ".mov", ".avi", ".thm"}
    images = [str(p) for p in Path(src_dir).rglob("*")
              if p.is_file() and p.suffix.lower() in exts]

    # images = [str(p) for p in Path(".\\To sort\\").rglob("*")]
    def date_sources(data):
        return "".join([v for k, v in data.items() if k.endswith((":DateTimeOriginal"))])
        # return {k: v for k, v in data.items()
        #         if k.endswith((":DateTimeOriginal", ":DateCreated", ":CreateDate"))}

    df_data = pd.DataFrame({
        "File Path"   : [],
        "Year"   : [],
        "Month"  : [],
        "Device" : []
        })

    # print(df_data)
    if images:
        with exiftool.ExifToolHelper() as et:
            for data in et.get_metadata(images):
                srcfilename = data["SourceFile"]
                device = data.get("EXIF:Model", "unknown")
                date = datetime.strptime(date_sources(data), "%Y:%m:%d %H:%M:%S")
                df_new = pd.DataFrame({
                    "File Path"   : [srcfilename],
                    "Year"   : [date.year],
                    "Month"  : [calendar.month_name[date.month]],
                    "Device" : [device]
                })
                # print("\"Working\"")
                df_data = pd.concat([df_data, df_new], ignore_index=True)
    # df_data.to_csv(cachefile)
    return df_data

def Read_File(src_dir):
    return read_metadata(src_dir)
    # if Path(cachefile).is_file():
    #     try:
    #         return pd.read_csv(cachefile)
    #     except:
    #         return read_metadata()
    # else:
    #     return read_metadata()

def safe_copy(src, dest_folder):
    src = Path(src)
    folder = Path(dest_folder)
    folder.mkdir(parents=True, exist_ok=True)

    dest = folder / src.name
    n = 1
    while dest.exists():
        if filecmp.cmp(src, dest, shallow=False):
            return None  # identical file already there
        dest = folder / f"{src.stem}_{n}{src.suffix}"
        n += 1

    # shutil.copy2(src, dest)
    print(f"{src}")
    print(f"\t{dest}")
    print("")
    return dest

def Sort(df_data):
    years = df_data["Year"].unique()
    for yr in years:
        df_selected_year = df_data.loc[df_data["Year"] == yr]
        months = df_selected_year["Month"].unique()
        for mth in months:
            df_selected_month = df_selected_year.loc[df_selected_year["Month"] == mth]
            devices = df_selected_month["Device"].unique()
            for dev in devices:
                year_whole_number = int(yr)
                month_num = list(calendar.month_name).index(mth)
                output_subdir = f"{output_dir}\\{year_whole_number}\\{month_num} {mth} {year_whole_number}\\{dev}"
                Path(output_subdir).mkdir(parents=True, exist_ok=True)
                df_selected_device = df_selected_month.loc[df_selected_month["Device"] == dev]
                for srcpath in df_selected_device["File Path"]:
                    # filename = srcpath.split("/")[-1]
                    # print(filename)
                    safe_copy(srcpath, output_subdir)



def pick(var):
    folder = filedialog.askdirectory()
    if folder:
        var.set(folder)

def run():
    if not source.get() or not dest.get():
        messagebox.showwarning("Missing folder", "Choose both folders.")
        return
    # call your sorting code here
    messagebox.showinfo("Ready", f"From {source.get()}\nTo {dest.get()}")
    # print("SORT")
    # print(dest.get())
    df_data = Read_File(source.get())
    Sort(df_data, output_dir)

for row, (label, var) in enumerate([("Source", source), ("Destination", dest)]):
    tk.Label(root, text=label).grid(row=row, column=0, padx=5, pady=5)
    tk.Entry(root, textvariable=var, width=40).grid(row=row, column=1)
    tk.Button(root, text="Browse", command=lambda v=var: pick(v)).grid(row=row, column=2, padx=5)

tk.Button(root, text="Sort", command=run).grid(row=2, column=1, pady=10)
root.mainloop()
