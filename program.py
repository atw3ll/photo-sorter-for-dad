from pathlib import Path
import exiftool

exts = {".jpg", ".jpeg", ".png", ".tiff", ".heic", ".mp4", ".cr2", ".cr3", ".arw", ".mov", ".avi", ".thm"}
images = [str(p) for p in Path(".\\To sort\\").rglob("*")
          if p.is_file() and p.suffix.lower() in exts]

# images = [str(p) for p in Path(".\\To sort\\").rglob("*")]

if images:
    with exiftool.ExifToolHelper() as et:
        for data in et.get_metadata(images):
            print(data["SourceFile"])
            print("  Camera:   ", data.get("EXIF:Model", "unknown"))
            print("  Taken:    ", data.get("EXIF:DateTimeOriginal", "unknown"))
            print("  TIME ALT: ", data.get("RIFF:DateTimeOriginal", "unknown"))
            print("  GPS:      ", data.get("Composite:GPSPosition", "none"))
