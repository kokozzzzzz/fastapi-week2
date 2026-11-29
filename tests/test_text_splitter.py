from app.rag.text_splitter import split_text


def test_split_text():

    text = "ABCDEFGHIJKLMNO"

    chunks = split_text(
        text,
        chunk_size=6,
        overlap=2,
    )

    assert chunks[0] == "ABCDEF"
    assert chunks[1] == "EFGHIJ"
    assert chunks[2] == "IJKLMN"
    assert chunks[3] == "MNO"