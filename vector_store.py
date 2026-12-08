# import os
# import sys
# import logging
# from pathlib import Path
# from typing import List, Optional
# from langchain_core.documents import Document
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_chroma import Chroma

# # إعداد التسجيل الخاص بعمليات المتجهات
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s - [%(levelname)s] - (%(filename)s:%(lineno)d) - %(message)s",
#     handlers=[logging.StreamHandler(sys.stdout)]
# )
# logger = logging.getLogger("HR_VECTOR_STORE")

# PERSIST_DIRECTORY = "./chroma_db"
# COLLECTION_NAME = "hr_resumes_collection"
# EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# # متغير تخزين مؤقت للنموذج لمنع إعادة تحميله في الذاكرة مع كل استدعاء
# _EMBEDDINGS_INSTANCE: Optional[HuggingFaceEmbeddings] = None


# def get_huggingface_embeddings() -> HuggingFaceEmbeddings:
#     """
#     تحميل نموذج التضمينات بطريقة آمنة وكسولة (Lazy-loaded Singleton) لتوفير الذاكرة والموارد.
#     """
#     global _EMBEDDINGS_INSTANCE
#     if _EMBEDDINGS_INSTANCE is None:
#         try:
#             logger.info(f"جاري تهيئة نموذج التضمينات لأول مرة: {EMBEDDING_MODEL_NAME}")
#             _EMBEDDINGS_INSTANCE = HuggingFaceEmbeddings(
#                 model_name=EMBEDDING_MODEL_NAME,
#                 model_kwargs={"device": "cpu"},
#                 encode_kwargs={"normalize_embeddings": True}
#             )
#             logger.info("تم تحميل نموذج التضمينات بنجاح.")
#         except Exception as e:
#             logger.critical(f"تعذر تحميل نموذج التضمين ({EMBEDDING_MODEL_NAME}): {str(e)}")
#             raise RuntimeError(f"خطأ في تهيئة نموذج التضمينات: {str(e)}")
#     return _EMBEDDINGS_INSTANCE


# def is_vector_store_initialized(persist_directory: str = PERSIST_DIRECTORY) -> bool:
#     """
#     فحص استباقي للتأكد من وجود قاعدة بيانات ChromaDB صالحة على القرص.
#     """
#     path = Path(persist_directory)
#     if not path.exists() or not path.is_dir():
#         return False
    
#     # فحص وجود ملف الفهرس الخاص بـ ChromaDB
#     sqlite_file = path / "chroma.sqlite3"
#     return sqlite_file.exists() and sqlite_file.stat().st_size > 0


# def get_or_create_vector_store(
#     persist_directory: str = PERSIST_DIRECTORY,
#     collection_name: str = COLLECTION_NAME
# ) -> Chroma:
#     """
#     استرجاع مرجع لقاعدة البيانات الشعاعية أو إنشاؤها إن لم تكن متوفرة مسبقاً.
#     """
#     try:
#         embeddings = get_huggingface_embeddings()
#         Path(persist_directory).mkdir(parents=True, exist_ok=True)

#         vector_store = Chroma(
#             collection_name=collection_name,
#             embedding_function=embeddings,
#             persist_directory=persist_directory
#         )
#         return vector_store
#     except Exception as e:
#         logger.exception(f"فشل الاتصال بقاعدة البيانات الشعاعية: {str(e)}")
#         raise RuntimeError(f"تعذر الاتصال بـ ChromaDB: {str(e)}")


# def add_documents_safely(
#     documents: List[Document],
#     persist_directory: str = PERSIST_DIRECTORY,
#     collection_name: str = COLLECTION_NAME
# ) -> int:
#     """
#     إضافة المقاطع النصية الجديدة إلى قاعدة البيانات الشعاعية دون فقدان البيانات القديمة،
#     مع استخدام معرفات فريدة (IDs) لتفادي التكرار.
#     """
#     if not documents:
#         logger.warning("تم استدعاء add_documents_safely بقائمة فارغة من المقاطع.")
#         return 0

#     try:
#         vector_store = get_or_create_vector_store(persist_directory, collection_name)
        
#         # استخراج المعرفات المخصصة من البيانات الوصفية لمنع التكرار
#         ids = [doc.metadata.get("chunk_id") for doc in documents]
        
#         logger.info(f"جاري حقن وتخزين {len(documents)} مقطع جديد في ChromaDB...")
#         vector_store.add_documents(documents=documents, ids=ids)
        
#         logger.info("تمت عملية الحفظ الشعاعي بنجاح.")
#         return len(documents)

#     except Exception as e:
#         logger.exception(f"حدث خطأ أثناء حفظ المقاطع في قاعدة البيانات الشعاعية: {str(e)}")
#         raise RuntimeError(f"فشلت عملية إدخال البيانات إلى مستودع المتجهات: {str(e)}")


# def query_similar_documents(
#     query_text: str,
#     top_k: int = 4,
#     persist_directory: str = PERSIST_DIRECTORY,
#     collection_name: str = COLLECTION_NAME
# ) -> List[Document]:
#     """
#     البحث الدلالي (Semantic Search) عن أكثر المقاطع صلة باستفسار التوظيف.
#     """
#     if not query_text or not query_text.strip():
#         logger.warning("استعلام فارغ، تم إرجاع قائمة فارغة.")
#         return []

#     if not is_vector_store_initialized(persist_directory):
#         logger.warning("محاولة بحث في قاعدة بيانات غير مهيأة بعد.")
#         return []

#     try:
#         vector_store = get_or_create_vector_store(persist_directory, collection_name)
#         retriever = vector_store.as_retriever(
#             search_type="similarity",
#             search_kwargs={"k": top_k}
#         )
#         results = retriever.invoke(query_text)
#         logger.info(f"تم استرجاع {len(results)} مقطع ذو صلة بالاستعلام بنجاح.")
#         return results

#     except Exception as e:
#         logger.exception(f"خطأ أثناء إجراء البحث الدلالي عن: '{query_text}': {str(e)}")
#         raise RuntimeError(f"فشل في استرجاع المقاطع الدلالية: {str(e)}")





























import os
import sys
import hashlib
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - (%(filename)s:%(lineno)d) - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("HR_VECTOR_STORE")

PERSIST_DIRECTORY = "./chroma_db"
COLLECTION_NAME = "hr_resumes_collection"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_EMBEDDINGS_INSTANCE: Optional[HuggingFaceEmbeddings] = None


def _has_local_hf_cache(model_name: str) -> bool:
    """
    التحقق مما إذا كان نموذج التضمين مخزناً محلياً لتفادي أخطاء الشبكة عند الإمكان.
    """
    cache_roots = []
    for env_var in ("HF_HOME", "HUGGINGFACE_HUB_CACHE", "SENTENCE_TRANSFORMERS_HOME"):
        val = os.getenv(env_var)
        if val:
            cache_roots.append(Path(val))
    cache_roots.append(Path.home() / ".cache" / "huggingface" / "hub")
    cache_roots.append(Path.home() / ".cache" / "torch" / "sentence_transformers")

    slug = "models--" + model_name.replace("/", "--")
    for root in cache_roots:
        if (root / slug).exists() or (root / model_name.replace("/", "_")).exists():
            return True
    return False


def get_huggingface_embeddings() -> HuggingFaceEmbeddings:
    """
    تحميل نموذج التضمينات بطريقة آمنة وكسولة (Lazy-loaded Singleton) مع دعم الوضع المحلي عند توفر الكاش.
    """
    global _EMBEDDINGS_INSTANCE
    if _EMBEDDINGS_INSTANCE is None:
        prefer_local_only = _has_local_hf_cache(EMBEDDING_MODEL_NAME)
        try:
            logger.info(
                f"جاري تهيئة نموذج التضمينات: {EMBEDDING_MODEL_NAME} (local_only={prefer_local_only})"
            )
            model_kwargs = {"device": "cpu"}
            if prefer_local_only:
                model_kwargs["local_files_only"] = True

            _EMBEDDINGS_INSTANCE = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL_NAME,
                model_kwargs=model_kwargs,
                encode_kwargs={"normalize_embeddings": True}
            )
            logger.info("تم تحميل نموذج التضمينات بنجاح.")
        except Exception as e:
            if prefer_local_only:
                logger.warning("فشل التحميل المحلي المباشر، جارٍ المحاولة بالسماح بالاتصال بالشبكة...")
                try:
                    _EMBEDDINGS_INSTANCE = HuggingFaceEmbeddings(
                        model_name=EMBEDDING_MODEL_NAME,
                        model_kwargs={"device": "cpu"},
                        encode_kwargs={"normalize_embeddings": True}
                    )
                    logger.info("تم تحميل نموذج التضمينات بنجاح.")
                    return _EMBEDDINGS_INSTANCE
                except Exception as retry_err:
                    e = retry_err

            logger.critical(f"تعذر تحميل نموذج التضمين ({EMBEDDING_MODEL_NAME}): {str(e)}")
            raise RuntimeError(f"خطأ في تهيئة نموذج التضمينات: {str(e)}")
    return _EMBEDDINGS_INSTANCE


def _sanitize_metadata(metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    ضمان أن جميع قيم البيانات الوصفية من الأنواع المدعومة في ChromaDB (str, int, float, bool).
    """
    if not metadata:
        return {}
    sanitized: Dict[str, Any] = {}
    for key, value in metadata.items():
        if value is None:
            continue
        if isinstance(value, (str, int, float, bool)):
            sanitized[str(key)] = value
        else:
            sanitized[str(key)] = str(value)
    return sanitized


def _build_chunk_id(doc: Document, fallback_index: int) -> str:
    """
    استخراج معرف فريد ومستقر لكل مقطع لضمان عدم تمرير None إلى ChromaDB.
    """
    existing_id = doc.metadata.get("chunk_id") if doc.metadata else None
    if isinstance(existing_id, str) and existing_id.strip():
        return existing_id.strip()

    digest_input = f"{fallback_index}:{doc.page_content}:{doc.metadata}".encode("utf-8", errors="ignore")
    return f"chunk_{hashlib.md5(digest_input).hexdigest()}"


def get_or_create_vector_store(
    persist_directory: str = PERSIST_DIRECTORY,
    collection_name: str = COLLECTION_NAME
) -> Chroma:
    """
    استرجاع مرجع لقاعدة البيانات الشعاعية أو إنشاؤها إن لم تكن متوفرة مسبقاً.
    """
    try:
        embeddings = get_huggingface_embeddings()
        Path(persist_directory).mkdir(parents=True, exist_ok=True)

        vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=persist_directory
        )
        return vector_store
    except Exception as e:
        logger.exception(f"فشل الاتصال بقاعدة البيانات الشعاعية: {str(e)}")
        raise RuntimeError(f"تعذر الاتصال بـ ChromaDB: {str(e)}")


def is_vector_store_initialized(
    persist_directory: str = PERSIST_DIRECTORY,
    collection_name: str = COLLECTION_NAME
) -> bool:
    """
    فحص استباقي للتأكد من وجود قاعدة بيانات ChromaDB صالحة وتحتوي على سجلات فعلية دون الاعتماد على خاصية داخلية.
    """
    path = Path(persist_directory)
    if not path.exists() or not path.is_dir():
        return False

    sqlite_file = path / "chroma.sqlite3"
    if not sqlite_file.exists() or sqlite_file.stat().st_size == 0:
        return False

    try:
        vector_store = get_or_create_vector_store(persist_directory, collection_name)
        existing = vector_store.get(limit=1)
        return bool(existing and existing.get("ids"))
    except Exception as e:
        logger.warning(f"تعذر التحقق من وجود سجلات في ChromaDB: {str(e)}")
        return False


def add_documents_safely(
    documents: List[Document],
    persist_directory: str = PERSIST_DIRECTORY,
    collection_name: str = COLLECTION_NAME
) -> int:
    """
    إضافة المقاطع النصية الجديدة إلى قاعدة البيانات الشعاعية دون فقدان البيانات القديمة،
    مع ضمان وجود معرفات فريدة وصحيحة لكل مقطع.
    """
    if not documents:
        logger.warning("تم استدعاء add_documents_safely بقائمة فارغة من المقاطع.")
        return 0

    try:
        vector_store = get_or_create_vector_store(persist_directory, collection_name)

        prepared_docs: List[Document] = []
        ids: List[str] = []

        for idx, doc in enumerate(documents):
            if not doc or not getattr(doc, "page_content", "").strip():
                continue
            clean_meta = _sanitize_metadata(doc.metadata)
            chunk_id = _build_chunk_id(doc, idx)
            clean_meta["chunk_id"] = chunk_id
            prepared_docs.append(Document(page_content=doc.page_content.strip(), metadata=clean_meta))
            ids.append(chunk_id)

        if not prepared_docs:
            logger.warning("لا توجد مقاطع نصية صالحة للإضافة بعد التنقية.")
            return 0

        logger.info(f"جاري حقن وتخزين {len(prepared_docs)} مقطع جديد في ChromaDB...")
        vector_store.add_documents(documents=prepared_docs, ids=ids)

        logger.info("تمت عملية الحفظ الشعاعي بنجاح.")
        return len(prepared_docs)

    except Exception as e:
        logger.exception(f"حدث خطأ أثناء حفظ المقاطع في قاعدة البيانات الشعاعية: {str(e)}")
        raise RuntimeError(f"فشلت عملية إدخال البيانات إلى مستودع المتجهات: {str(e)}")


def query_similar_documents(
    query_text: str,
    top_k: int = 4,
    persist_directory: str = PERSIST_DIRECTORY,
    collection_name: str = COLLECTION_NAME
) -> List[Document]:
    """
    البحث الدلالي (Semantic Search) عن أكثر المقاطع صلة باستفسار التوظيف.
    """
    if not query_text or not query_text.strip():
        logger.warning("استعلام فارغ، تم إرجاع قائمة فارغة.")
        return []

    if not is_vector_store_initialized(persist_directory, collection_name):
        logger.warning("محاولة بحث في قاعدة بيانات غير مهيأة أو فارغة.")
        return []

    safe_top_k = max(1, int(top_k))

    try:
        vector_store = get_or_create_vector_store(persist_directory, collection_name)
        retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": safe_top_k}
        )
        results = retriever.invoke(query_text.strip())
        logger.info(f"تم استرجاع {len(results)} مقطع ذو صلة بالاستعلام بنجاح.")
        return results

    except Exception as e:
        logger.exception(f"خطأ أثناء إجراء البحث الدلالي عن: '{query_text}': {str(e)}")
        raise RuntimeError(f"فشل في استرجاع المقاطع الدلالية: {str(e)}")