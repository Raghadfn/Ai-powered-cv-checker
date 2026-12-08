# import os
# import sys
# import logging
# from pathlib import Path
# from typing import List, Tuple
# import pypdf
# from langchain_core.documents import Document
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter

# # إعداد المسجل العام (Logger) لتتبع جميع العمليات ومعالجة الاستثناءات
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s - [%(levelname)s] - (%(filename)s:%(lineno)d) - %(message)s",
#     handlers=[logging.StreamHandler(sys.stdout)]
# )
# logger = logging.getLogger("HR_INGEST")

# # المسار الافتراضي لحفظ ملفات السير الذاتية المرفوعة
# DATA_STORAGE_DIR = Path("./data")


# def ensure_directory_exists(directory_path: Path) -> None:
#     """
#     التحقق الاستباقي من وجود المجلد وإنشاؤه بشكل آمن إذا لم يكن موجوداً.
#     """
#     try:
#         directory_path.mkdir(parents=True, exist_ok=True)
#         logger.info(f"تم التحقق من جاهزية المجلد: {directory_path.resolve()}")
#     except Exception as e:
#         logger.critical(f"فشل في إنشاء أو الوصول للمجلد {directory_path}: {str(e)}")
#         raise PermissionError(f"تعذر إنشاء مجلد التخزين: {str(e)}")


# def validate_pdf_content(file_path: Path) -> Tuple[bool, str]:
#     """
#     فحص دفاعي صارم لملف الـ PDF قبل تحليله:
#     1. التحقق من حجم الملف (تجنب الملفات الفارغة 0 بايت).
#     2. التحقق من التوقيع الثنائي للـ PDF (%PDF-).
#     3. فحص ما إذا كان الملف تالفاً أو محمياً بكلمة مرور.
#     4. التحقق من احتواء الملف على نصوص رقمية قابلة للاستخراج وليست صوراً فقط.
#     """
#     try:
#         # فحص الحجم
#         if not file_path.exists() or file_path.stat().st_size == 0:
#             return False, "الملف فارغ أو غير موجود على القرص."

#         # فحص الترويسة الثنائية للملف للتأكد من أنه PDF حقيقي
#         with open(file_path, "rb") as f:
#             header = f.read(5)
#             if header != b"%PDF-":
#                 return False, "الملف ليس ملف PDF صالحاً (توقيع الترويسة غير مطابق)."

#         # فحص إمكانية القراءة وفك التشفير واستخراج النصوص
#         reader = pypdf.PdfReader(str(file_path))
#         if reader.is_encrypted:
#             return False, "الملف محمي بكلمة مرور ولا يمكن معالجته تلقائياً."

#         total_pages = len(reader.pages)
#         if total_pages == 0:
#             return False, "الملف لا يحتوي على أي صفحات."

#         extracted_text_length = 0
#         for page in reader.pages:
#             page_text = page.extract_text() or ""
#             extracted_text_length += len(page_text.strip())

#         # إذا كان النص المستخرج شديد القصر، فالملف غالباً عبارة عن صورة ممسوحة ضوئياً (OCR مطلوب)
#         if extracted_text_length < 30:
#             return False, "الملف لا يحتوي على نص قابل للقراءة (قد يكون صورة ممسوحة ضوئياً أو مستنداً فارغاً)."

#         return True, "الملف سليم ويحتوي على بيانات نصية صالحة."

#     except Exception as e:
#         logger.error(f"خطأ أثناء فحص سلامة الملف {file_path.name}: {str(e)}")
#         return False, f"الملف تالف أو غير قابل للقراءة: {str(e)}"


# def save_uploaded_file(uploaded_file, target_directory: Path = DATA_STORAGE_DIR) -> Path:
#     """
#     حفظ الملف المرفوع من واجهة Streamlit بأمان في مسار التخزين المحلي.
#     """
#     ensure_directory_exists(target_directory)
    
#     # تنظيف وتأمين اسم الملف لتفادي هجمات المسارات الملتوية (Path Traversal)
#     safe_filename = Path(uploaded_file.name).name
#     destination_path = target_directory / safe_filename

#     try:
#         with open(destination_path, "wb") as buffer:
#             buffer.write(uploaded_file.getbuffer())
        
#         logger.info(f"تم حفظ الملف بنجاح في: {destination_path.resolve()}")
#         return destination_path
#     except Exception as e:
#         logger.error(f"فشل أثناء كتابة الملف المرفوع {safe_filename}: {str(e)}")
#         raise IOError(f"تعذر حفظ الملف على القرص: {str(e)}")


# def parse_and_chunk_pdf(
#     pdf_path: Path,
#     chunk_size: int = 1000,
#     chunk_overlap: int = 150
# ) -> List[Document]:
#     """
#     تحميل مستند PDF محدد، وتقسيمه إلى أجزاء متداخلة مع الحفاظ على البيانات الوصفية (Metadata).
#     """
#     # 1. الفحص الدفاعي للملف
#     is_valid, validation_msg = validate_pdf_content(pdf_path)
#     if not is_valid:
#         logger.warning(f"تم رفض الملف {pdf_path.name}: {validation_msg}")
#         raise ValueError(f"رفض الملف [{pdf_path.name}]: {validation_msg}")

#     try:
#         # 2. تحميل المستند عبر PyPDFLoader
#         logger.info(f"بدء استخراج البيانات من: {pdf_path.name}")
#         loader = PyPDFLoader(str(pdf_path))
#         raw_documents = loader.load()

#         if not raw_documents:
#             raise ValueError(f"تعذر استخراج أي محتوى من المستند: {pdf_path.name}")

#         # 3. إعداد مقسم النصوص المتكرر (Recursive Character Text Splitter)
#         text_splitter = RecursiveCharacterTextSplitter(
#             chunk_size=chunk_size,
#             chunk_overlap=chunk_overlap,
#             separators=["\n\n", "\n", " ", ""],
#             add_start_index=True
#         )

#         # 4. تقطيع المستندات
#         chunks = text_splitter.split_documents(raw_documents)

#         # 5. تنقية وتثبيت البيانات الوصفية الغنية لكل مقطع
#         processed_chunks: List[Document] = []
#         for index, chunk in enumerate(chunks):
#             content = chunk.page_content.strip()
#             if not content:
#                 continue

#             # تحسين البيانات الوصفية الملحقة بالمقطع
#             chunk.metadata["source"] = str(pdf_path.name)
#             chunk.metadata["file_name"] = str(pdf_path.name)
#             # إضافة 1 إلى رقم الصفحة ليكون بدلالة فهرسة بشرية (1, 2, ...)
#             chunk.metadata["page"] = int(chunk.metadata.get("page", 0)) + 1
#             chunk.metadata["chunk_id"] = f"{pdf_path.stem}_p{chunk.metadata['page']}_c{index}"

#             processed_chunks.append(chunk)

#         logger.info(f"تم استخراج وتوليد {len(processed_chunks)} مقطع بنجاح من: {pdf_path.name}")
#         return processed_chunks

#     except Exception as e:
#         logger.exception(f"خطأ غير متوقع أثناء معالجة وتقطيع المستند {pdf_path.name}: {str(e)}")
#         raise


















import os
import re
import sys
import hashlib
import logging
from pathlib import Path
from typing import List, Tuple
import pypdf
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - (%(filename)s:%(lineno)d) - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("HR_INGEST")

DATA_STORAGE_DIR = Path("./data")


def ensure_directory_exists(directory_path: Path) -> None:
    """
    التحقق الاستباقي من وجود المجلد وإنشاؤه بشكل آمن إذا لم يكن موجوداً.
    """
    try:
        directory_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"تم التحقق من جاهزية المجلد: {directory_path.resolve()}")
    except Exception as e:
        logger.critical(f"فشل في إنشاء أو الوصول للمجلد {directory_path}: {str(e)}")
        raise PermissionError(f"تعذر إنشاء مجلد التخزين: {str(e)}")


def clean_extracted_text(text: str) -> str:
    """
    تنظيف النص المستخرج من صفحات PDF لتقليل الضوضاء وتحسين جودة التقطيع.
    """
    if not text:
        return ""

    # إزالة محارف التحكم غير الطباعية باستثناء الأسطر الجديدة والمسافات
    cleaned = re.sub(r"[^\S\r\n]+", " ", text)

    # دمج الحروف العربية المفصولة بمسافات مفردة ناتجة عن بعض أدوات تصدير PDF
    cleaned = re.sub(r"(?<=[\u0600-\u06FF])\s+(?=[\u0600-\u06FF])", "", cleaned)

    # تقليص الأسطر الفارغة المتكررة إلى سطرين كحد أقصى
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

    lines = [line.strip() for line in cleaned.splitlines()]
    return "\n".join(line for line in lines if line).strip()


def validate_pdf_content(file_path: Path) -> Tuple[bool, str]:
    """
    فحص دفاعي صارم لملف الـ PDF قبل تحليله.
    """
    try:
        if not file_path.exists() or file_path.stat().st_size == 0:
            return False, "الملف فارغ أو غير موجود على القرص."

        with open(file_path, "rb") as f:
            header = f.read(5)
            if header != b"%PDF-":
                return False, "الملف ليس ملف PDF صالحاً (توقيع الترويسة غير مطابق)."

        reader = pypdf.PdfReader(str(file_path))
        if reader.is_encrypted:
            return False, "الملف محمي بكلمة مرور ولا يمكن معالجته تلقائياً."

        total_pages = len(reader.pages)
        if total_pages == 0:
            return False, "الملف لا يحتوي على أي صفحات."

        extracted_text_length = 0
        for page in reader.pages:
            page_text = clean_extracted_text(page.extract_text() or "")
            extracted_text_length += len(page_text)

        if extracted_text_length < 30:
            return False, "الملف لا يحتوي على نص رقمي كافٍ (قد يكون صورة ممسوحة ضوئياً أو مستنداً فارغاً)."

        return True, "الملف سليم ويحتوي على بيانات نصية صالحة."

    except Exception as e:
        logger.error(f"خطأ أثناء فحص سلامة الملف {file_path.name}: {str(e)}")
        return False, f"الملف تالف أو غير قابل للقراءة: {str(e)}"


def save_uploaded_file(uploaded_file, target_directory: Path = DATA_STORAGE_DIR) -> Path:
    """
    حفظ الملف المرفوع من واجهة Streamlit بأمان ومنع الكتابة فوق ملفات مختلفة بالاسم نفسه.
    """
    ensure_directory_exists(target_directory)

    raw_bytes = bytes(uploaded_file.getbuffer())
    if not raw_bytes:
        raise ValueError("الملف المرفوع فارغ (0 بايت).")

    content_hash = hashlib.md5(raw_bytes).hexdigest()[:8]
    original_path = Path(uploaded_file.name)
    safe_stem = re.sub(r"[^\w\u0600-\u06FF\-]+", "_", original_path.stem).strip("_") or "resume"
    safe_ext = original_path.suffix.lower() or ".pdf"
    unique_filename = f"{safe_stem}_{content_hash}{safe_ext}"
    destination_path = target_directory / unique_filename

    try:
        with open(destination_path, "wb") as buffer:
            buffer.write(raw_bytes)

        logger.info(f"تم حفظ الملف بنجاح في: {destination_path.resolve()}")
        return destination_path
    except Exception as e:
        logger.error(f"فشل أثناء كتابة الملف المرفوع {unique_filename}: {str(e)}")
        raise IOError(f"تعذر حفظ الملف على القرص: {str(e)}")


def parse_and_chunk_pdf(
    pdf_path: Path,
    chunk_size: int = 1000,
    chunk_overlap: int = 150
) -> List[Document]:
    """
    تحميل مستند PDF محدد، وتنظيف نصوصه وتقسيمه إلى أجزاء متداخلة مع الحفاظ على البيانات الوصفية.
    """
    pdf_path = Path(pdf_path)
    is_valid, validation_msg = validate_pdf_content(pdf_path)
    if not is_valid:
        logger.warning(f"تم رفض الملف {pdf_path.name}: {validation_msg}")
        raise ValueError(f"رفض الملف [{pdf_path.name}]: {validation_msg}")

    try:
        logger.info(f"بدء استخراج البيانات من: {pdf_path.name}")
        loader = PyPDFLoader(str(pdf_path))
        raw_documents = loader.load()

        if not raw_documents:
            raise ValueError(f"تعذر استخراج أي محتوى من المستند: {pdf_path.name}")

        cleaned_documents: List[Document] = []
        for doc in raw_documents:
            cleaned_text = clean_extracted_text(doc.page_content)
            if not cleaned_text:
                continue
            doc.page_content = cleaned_text
            cleaned_documents.append(doc)

        if not cleaned_documents:
            raise ValueError(f"النصوص المستخرجة فارغة بعد التنظيف في المستند: {pdf_path.name}")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
            add_start_index=True
        )

        chunks = text_splitter.split_documents(cleaned_documents)

        processed_chunks: List[Document] = []
        for index, chunk in enumerate(chunks):
            content = chunk.page_content.strip()
            if not content:
                continue

            page_number = int(chunk.metadata.get("page", 0)) + 1
            chunk.metadata["source"] = str(pdf_path.name)
            chunk.metadata["file_name"] = str(pdf_path.name)
            chunk.metadata["page"] = page_number
            chunk.metadata["chunk_id"] = f"{pdf_path.stem}_p{page_number}_c{index}"

            processed_chunks.append(chunk)

        if not processed_chunks:
            raise ValueError(f"تعذر توليد أي مقاطع نصية صالحة من المستند: {pdf_path.name}")

        logger.info(f"تم استخراج وتوليد {len(processed_chunks)} مقطع بنجاح من: {pdf_path.name}")
        return processed_chunks

    except Exception as e:
        logger.exception(f"خطأ غير متوقع أثناء معالجة وتقطيع المستند {pdf_path.name}: {str(e)}")
        raise