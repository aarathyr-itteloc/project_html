import os
import shutil

from textnode import *

STATIC_DIR = "static"
PUBLIC_DIR = "public"

def generate_content() -> None:   # pulisce e avvia la copia
    if not os.path.exists(STATIC_DIR):
        raise FileNotFoundError(f"source directory not found: {STATIC_DIR}")
    if os.path.exists(PUBLIC_DIR):
        print("rimuovo la vecchia cartella public")
        shutil.rmtree(PUBLIC_DIR)
    print("creo la nuova cartella public")
    os.mkdir(PUBLIC_DIR)
    print("inizio la copia")
    copy_contents(STATIC_DIR, PUBLIC_DIR)
    print("fine copia")

def copy_contents(source: str, destination: str) -> None: # ricorsiva
    for name in os.listdir(source):
        source_path = os.path.join(source, name)
        destination_path = os.path.join(destination, name)

        if os.path.isfile(source_path):
            print(f"Copying {source_path} -> {destination_path}")
            shutil.copy(source_path, destination_path)
        else:
            print(f"Creating directory {destination_path}")
            os.mkdir(destination_path)
            copy_contents(source_path, destination_path)

def main():
    generate_content()

main()
