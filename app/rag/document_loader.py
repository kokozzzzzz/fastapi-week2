from pathlib import Path

import pymupdf


def load_txt(file_path: str) -> str:
    """
    解析txt文档
    """

    path = Path(file_path)

    return path.read_text(
        encoding="utf-8"
    )

def load_pdf(file_path: str) -> str:
    """
    解析pdf文档
    """
    path = Path(file_path)

    pages = []

    with pymupdf.open(path) as document:

        for page_number, page in enumerate(document):

            text = page.get_text()

            if text.strip():
                pages.append(
                    f"[第{page_number+1}页\n{text}]"
                )

    return "\n\n".join(pages)


def load_document(file_path: str) -> str:
    path = Path(file_path)

    suffix = path.suffix.lower()

    if suffix ==".txt":
        return load_txt(str(path))

    if suffix ==".pdf":
        return load_pdf(str(path))

    raise ValueError(
        f"暂不支持的文件类型：{suffix}"
    )


