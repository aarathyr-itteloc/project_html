import os
import shutil
import sys

from block_markdown import markdown_to_html_node

STATIC_DIR = "static"
DOCS_DIR = "docs"

def generate_content() -> None:   # pulisce e avvia la copia
    if not os.path.exists(STATIC_DIR):
        raise FileNotFoundError(f"source directory not found: {STATIC_DIR}")
    if os.path.exists(DOCS_DIR):
        print("rimuovo la vecchia cartella docs")
        shutil.rmtree(DOCS_DIR)
    print("creo la nuova cartella docs")
    os.mkdir(DOCS_DIR)
    print("inizio la copia")
    copy_contents(STATIC_DIR, DOCS_DIR)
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

def extract_title(markdown: str) -> str:
    for line in markdown.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError("no h1 header found in markdown")

def generate_page(from_path: str, template_path: str, dest_path: str, basepath: str) -> None:
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, encoding="utf-8") as f:
        markdown = f.read()
    with open(template_path, encoding="utf-8") as f:
        template = f.read()
    content=markdown_to_html_node(markdown).to_html()
    title=extract_title(markdown)
    final=template.replace("{{ Title }}",title).replace("{{ Content }}",content)
    final = final.replace('href="/', f'href="{basepath}')
    final = final.replace('src="/', f'src="{basepath}')
    dest_dir = os.path.dirname(dest_path)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)
    with open(dest_path,'w',encoding="utf-8") as f:
        f.write(final)

def generate_pages_recursive(content_dir: str, template_path: str, dest_dir: str, basepath: str) -> None:
    for name in os.listdir(content_dir):
        source_path = os.path.join(content_dir, name)

        if os.path.isdir(source_path):
            generate_pages_recursive(
                source_path, template_path, os.path.join(dest_dir, name), basepath
            )
        elif name.endswith(".md"):
            html_name = os.path.splitext(name)[0] + ".html"
            generate_page(source_path, template_path, os.path.join(dest_dir, html_name),basepath)

def main():
    if len(sys.argv)>1:
        basepath=sys.argv[1]
    else:
        basepath="/"
    generate_content()
    generate_pages_recursive("content", "template.html", DOCS_DIR, basepath)

if __name__ == "__main__":
    main()
