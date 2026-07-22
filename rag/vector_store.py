"""向量库管理 —— Chroma 持久化向量库。"""

from __future__ import annotations

import os
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from model.factory import embed_model
from utils.config_handler import load_chroma_config
from utils.file_handler import pdf_loader, txt_loader, listdir_with_allowed_type, get_file_md5_hex
from utils.logger_handler import logger
from utils.path_tool import get_abs_path


class VectorStoreService:
    """Chroma 向量库管理服务。"""

    def __init__(self) -> None:
        chroma_conf = load_chroma_config()
        persist_dir = get_abs_path(chroma_conf["persist_directory"])

        self.vector_store = Chroma(
            collection_name=chroma_conf["collection_name"],
            embedding_function=embed_model,
            persist_directory=persist_dir,
        )
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf["chunk_size"],
            chunk_overlap=chroma_conf["chunk_overlap"],
            separators=chroma_conf["separators"],
            length_function=len,
        )
        self._chroma_conf = chroma_conf

    def get_retriever(self):
        k = self._chroma_conf.get("k", 3)
        return self.vector_store.as_retriever(search_kwargs={"k": k})

    def load_document(self) -> None:
        """从 data/ 目录加载文档，MD5 去重后向量化入库。"""
        md5_store_path = get_abs_path(self._chroma_conf["md5_hex_store"])
        processed_md5s = self._load_processed_md5s(md5_store_path)

        allowed_files = listdir_with_allowed_type(
            get_abs_path(self._chroma_conf["data_path"]),
            tuple(self._chroma_conf["allow_knowledge_file_type"]),
        )

        for file_path in allowed_files:
            md5_hex = get_file_md5_hex(file_path)
            if md5_hex is None:
                continue
            if md5_hex in processed_md5s:
                logger.info("[加载知识库] %s 内容已存在知识库内，跳过", file_path)
                continue

            try:
                documents = self._load_file_documents(file_path)
                if not documents:
                    logger.warning("[加载知识库] %s 内没有有效文本内容，跳过", file_path)
                    continue

                split_docs = self.spliter.split_documents(documents)
                if not split_docs:
                    logger.warning("[加载知识库] %s 分片后没有有效文本内容，跳过", file_path)
                    continue

                self.vector_store.add_documents(split_docs)
                self._append_md5(md5_store_path, md5_hex)
                logger.info("[加载知识库] %s 内容加载成功", file_path)
            except Exception:
                logger.error("[加载知识库] %s 加载失败", file_path, exc_info=True)

    @staticmethod
    def _load_processed_md5s(store_path: str) -> set[str]:
        path = Path(store_path)
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
            return set()
        return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}

    @staticmethod
    def _append_md5(store_path: str, md5_hex: str) -> None:
        with open(store_path, "a", encoding="utf-8") as f:
            f.write(md5_hex + "\n")

    @staticmethod
    def _load_file_documents(read_path: str) -> list[Document]:
        if read_path.endswith(".txt"):
            return txt_loader(read_path)
        if read_path.endswith(".pdf"):
            return pdf_loader(read_path)
        return []


__all__ = ["VectorStoreService"]


if __name__ == "__main__":
    vs = VectorStoreService()
    vs.load_document()
    retriever = vs.get_retriever()
    for r in retriever.invoke("迷路"):
        print(r.page_content)
        print("-" * 20)
