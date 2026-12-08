# import os
# import sys
# import logging
# from typing import List, Tuple
# import streamlit as st
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.documents import Document
# from langchain_ollama import ChatOllama 

# # تعريف النموذج
# llm = ChatOllama(model="llama3.2", temperature=0.01)

# # استيراد الوحدات البرمجية من الملفات السابقة
# from ingest import (
#     save_uploaded_file,
#     parse_and_chunk_pdf,
#     DATA_STORAGE_DIR
# )
# from vector_store import (
#     add_documents_safely,
#     query_similar_documents,
#     is_vector_store_initialized,
#     PERSIST_DIRECTORY
# )

# # إعداد التسجيل لتطبيق Streamlit
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s - [%(levelname)s] - (%(filename)s:%(lineno)d) - %(message)s"
# )
# logger = logging.getLogger("HR_APP_UI")

# # ضبط إعدادات الصفحة الاحترافية
# st.set_page_config(
#     page_title="مساعد تقييم السير الذاتية | Senior HR Assistant",
#     page_icon="🎯",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# def build_evaluation_chain():
#     """
#     تهيئة النموذج اللغوي محلياً عبر ChatOllama.
#     """
#     try:
#         # التوجيه الحازم المخصص لمسؤول الموارد البشرية
#         system_instruction = (
#             "أنت خبير توظيف ومستشار موارد بشرية أول (Senior HR Recruiter & Talent Evaluator).\n"
#             "مهمتك فحص وتحليل السير الذاتية المرفقة بدقة موضوعية تامة.\n\n"
#             "القواعد الصارمة للتقييم:\n"
#             "1. اعتمد حصراً وبشكل قطعي على المعلومات الموجودة داخل 'السياق المتاح'.\n"
#             "2. يُمنع منعاً باتاً افتراض أو تخمين أي خبرة أو مهارة أو أداة تقنية ما لم تكن مكتوبة صراحة.\n"
#             "3. إذا كان الجواب غير موجود في النصوص المعطاة، أو كانت التفاصيل غير كافية، أجب حصراً بهذه الجملة فقط:\n"
#             "   'المعلومة غير متوفرة في المستندات'.\n"
#         )
        
#         prompt = ChatPromptTemplate.from_messages([
#             ("system", system_instruction),
#             ("human", "السياق المتاح:\n{context}\n\nالسؤال:\n{question}")
#         ])
        
#         return prompt | llm
        
#     except Exception as e:
#         logger.error(f"فشل في تهيئة ChatOllama: {str(e)}")
#         raise RuntimeError(f"خطأ في تهيئة نموذج الذكاء الاصطناعي المحلي: {str(e)}")

# # --- الجزء المتبقي من الواجهة ---
# def format_context_string(documents: List[Document]) -> str:
#     return "\n\n".join([doc.page_content for doc in documents])

# # 1. الشريط الجانبي (Sidebar)
# with st.sidebar:
#     st.header("⚙️ إعدادات النظام")
#     st.success("🟢 النظام يعمل محلياً عبر Ollama (llama3.2)\nبدون حاجة لمفاتيح API.")
#     token_valid = True

#     st.markdown("---")
#     st.subheader("📥 رفع السير الذاتية")
#     uploaded_files = st.file_uploader("اختر ملفات PDF:", type=["pdf"], accept_multiple_files=True)
    
#     if st.button("معالجة الملفات المرفوعة"):
#         if not uploaded_files:
#             st.warning("لم يتم اختيار أي ملف.")
#         else:
#             with st.spinner("جاري المعالجة..."):
#                 all_chunks = []
#                 for uploaded_file in uploaded_files:
#                     try:
#                         filepath = save_uploaded_file(uploaded_file)
#                         chunks = parse_and_chunk_pdf(filepath)
#                         all_chunks.extend(chunks)
#                     except Exception as e:
#                         st.error(f"خطأ في معالجة {uploaded_file.name}: {e}")
                
#                 if all_chunks:
#                     add_documents_safely(all_chunks)
#                     st.success(f"تمت معالجة {len(all_chunks)} جزء وإضافتها بنجاح.")
#                 else:
#                     st.warning("لم يتم استخراج أي بيانات صالحة للتحليل.⚠️")

#     # تحديد عدد المقاطع المسترجعة
#     top_k_slider = st.slider("عدد المقاطع المسترجعة (Top-K):", min_value=1, max_value=8, value=4)

# # 2. اللوحة الرئيسية (Main Evaluation Area)
# st.title("🎯 المساعد الذكي لتقييم السير الذاتية (HR Evaluation Assistant)")
# st.markdown("أداة متقدمة لمسؤولي التوظيف لتحليل مؤهلات المرشحين.")

# # صندوق إدخال الاستفسار
# hr_query = st.text_area("اطرح سؤال التقييم الوظيفي:", height=100)
# submit_query = st.button("🔎 تحليل وتقييم", type="primary")

# if submit_query:
#     if not hr_query or not hr_query.strip():
#         st.warning("يرجى كتابة سؤال.")
#     elif not is_vector_store_initialized(PERSIST_DIRECTORY):
#         st.error("قاعدة البيانات فارغة.")
#     else:
#         with st.spinner("جاري البحث والتحليل..."):
#             try:
#                 matched_chunks = query_similar_documents(hr_query, top_k=top_k_slider)
#                 if not matched_chunks:
#                     st.info("المعلومة غير متوفرة في المستندات.")
#                 else:
#                     context_str = format_context_string(matched_chunks)
#                     chain = build_evaluation_chain()
#                     response = chain.invoke({"context": context_str, "question": hr_query})
#                     answer_text = response.content if hasattr(response, "content") else str(response)
#                     st.markdown("### 📊 التقييم:")
#                     st.info(answer_text)
#             except Exception as e:
#                 st.error(f"خطأ: {e}")































import os
import logging
from typing import List, Any
import streamlit as st
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

from ingest import (
    save_uploaded_file,
    parse_and_chunk_pdf,
    DATA_STORAGE_DIR
)
from vector_store import (
    add_documents_safely,
    query_similar_documents,
    is_vector_store_initialized,
    PERSIST_DIRECTORY
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - (%(filename)s:%(lineno)d) - %(message)s"
)
logger = logging.getLogger("HR_APP_UI")

st.set_page_config(
    page_title="مساعد تقييم السير الذاتية | Senior HR Assistant",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

HF_MODEL_ID = "meta-llama/Llama-3.1-8B-Instruct"


def parse_hf_keys(raw_keys: str) -> List[str]:
    if not raw_keys:
        return []
    normalized = raw_keys.replace("\n", ",").replace(";", ",")
    keys: List[str] = []
    for item in normalized.split(","):
        cleaned = item.strip()
        if cleaned and cleaned not in keys:
            keys.append(cleaned)
    return keys


def build_hf_evaluation_chain(
    api_key: str,
    model_id: str = HF_MODEL_ID,
    max_new_tokens: int = 250
):
    llm_endpoint = HuggingFaceEndpoint(
        repo_id=model_id,
        huggingfacehub_api_token=api_key,
        temperature=0.01,
        max_new_tokens=max(16, int(max_new_tokens)),
        timeout=60
    )
    chat_model = ChatHuggingFace(llm=llm_endpoint)

    system_instruction = (
        "أنت خبير توظيف ومستشار موارد بشرية أول (Senior HR Recruiter & Talent Evaluator).\n"
        "مهمتك فحص وتحليل السير الذاتية المرفقة بدقة موضوعية تامة وبإيجاز واضح.\n\n"
        "القواعد الصارمة للتقييم:\n"
        "1. اعتمد حصراً وبشكل قطعي على المعلومات الموجودة داخل 'السياق المتاح'.\n"
        "2. يُمنع منعاً باتاً افتراض أو تخمين أي خبرة أو مهارة أو أداة تقنية ما لم تكن مكتوبة صراحة.\n"
        "3. إذا كان الجواب غير موجود في النصوص المعطاة، أو كانت التفاصيل غير كافية، أجب حصراً بهذه الجملة فقط:\n"
        "   'المعلومة غير متوفرة في المستندات'.\n"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_instruction),
        ("human", "السياق المتاح:\n{context}\n\nالسؤال:\n{question}")
    ])

    return prompt | chat_model


def invoke_with_key_rotation(
    api_keys: List[str],
    context_str: str,
    question: str,
    model_id: str = HF_MODEL_ID,
    max_new_tokens: int = 250
) -> str:
    if not api_keys:
        raise ValueError("لا توجد مفاتيح Hugging Face صالحة للتنفيذ.")

    last_error: Any = None
    for idx, key in enumerate(api_keys, start=1):
        try:
            chain = build_hf_evaluation_chain(
                api_key=key,
                model_id=model_id,
                max_new_tokens=max_new_tokens
            )
            response = chain.invoke({"context": context_str, "question": question})
            content = response.content if hasattr(response, "content") else str(response)
            if isinstance(content, list):
                content = " ".join(
                    part.get("text", str(part)) if isinstance(part, dict) else str(part)
                    for part in content
                )
            return str(content).strip()
        except Exception as e:
            last_error = e
            logger.warning(f"فشل الطلب باستخدام مفتاح Hugging Face رقم {idx}: {str(e)}")
            continue

    raise RuntimeError(
        f"تعذر إكمال التقييم بعد تجربة جميع المفاتيح ({len(api_keys)}). آخر خطأ: {last_error}"
    )


def _normalize_retrieved_docs(documents: List[Any]) -> List[Document]:
    normalized_docs: List[Document] = []
    for item in documents or []:
        if isinstance(item, tuple) and len(item) >= 1:
            item = item[0]
        if isinstance(item, Document):
            if item.page_content and item.page_content.strip():
                normalized_docs.append(item)
        elif hasattr(item, "page_content"):
            text = str(getattr(item, "page_content", "")).strip()
            meta = getattr(item, "metadata", {}) or {}
            if text:
                normalized_docs.append(Document(page_content=text, metadata=meta))
    return normalized_docs


def format_context_string(documents: List[Document], max_chars_per_doc: int = 900) -> str:
    formatted_parts: List[str] = []
    for idx, doc in enumerate(documents, start=1):
        meta = doc.metadata or {}
        file_name = meta.get("file_name") or meta.get("source") or "غير محدد"
        page_num = meta.get("page", "غير محدد")
        trimmed_text = doc.page_content.strip()[:max_chars_per_doc]
        formatted_parts.append(
            f"[مقطع {idx} | الملف: {file_name} | الصفحة: {page_num}]\n{trimmed_text}"
        )
    return "\n\n---\n\n".join(formatted_parts)


if "last_evaluation" not in st.session_state:
    st.session_state.last_evaluation = None
if "last_sources" not in st.session_state:
    st.session_state.last_sources = []


# 1. الشريط الجانبي (Sidebar)
with st.sidebar:
    st.header("⚙️ إعدادات النظام")
    env_keys = os.getenv("HF_TOKEN", "") or os.getenv("HUGGINGFACEHUB_API_TOKEN", "")
    raw_keys_input = st.text_area(
        "مفاتيح Hugging Face API (مفصولة بفاصلة أو سطر):",
        value=env_keys,
        height=90,
        help="يتم التدوير تلقائياً بين المفاتيح عند مواجهة فشل أو حد استهلاك"
    )
    hf_model_input = st.text_input("معرّف النموذج على Hugging Face:", value=HF_MODEL_ID)
    hf_keys = parse_hf_keys(raw_keys_input)

    if hf_keys:
        st.success(f"🟢 تم تحميل {len(hf_keys)} مفتاح Hugging Face")
    else:
        st.warning("🟡 أدخل مفتاح Hugging Face API واحداً على الأقل.")

    max_tokens_slider = st.slider(
        "الحد الأقصى لطول الإجابة (Tokens):",
        min_value=60,
        max_value=700,
        value=250,
        step=20,
        help="تقليل القيمة يقلل استهلاك الرصيد في كل طلب"
    )
    top_k_slider = st.slider(
        "عدد المقاطع المسترجعة (Top-K):",
        min_value=1,
        max_value=8,
        value=2
    )

    if st.button("🧪 اختبار الاتصال بأقل استهلاك"):
        if not hf_keys:
            st.error("أدخلي مفتاحاً أولاً.")
        else:
            try:
                test_reply = invoke_with_key_rotation(
                    api_keys=hf_keys,
                    context_str="المرشح يجيد Python.",
                    question="ما اللغة المذكورة؟",
                    model_id=hf_model_input.strip() or HF_MODEL_ID,
                    max_new_tokens=20
                )
                st.success(f"الاتصال ناجح: {test_reply}")
            except Exception as e:
                st.error(f"فشل الاختبار: {e}")

    st.markdown("---")
    st.subheader("📥 رفع السير الذاتية")
    uploaded_files = st.file_uploader("اختر ملفات PDF:", type=["pdf"], accept_multiple_files=True)

    if st.button("معالجة الملفات المرفوعة"):
        if not uploaded_files:
            st.warning("لم يتم اختيار أي ملف.")
        else:
            with st.spinner("جاري المعالجة..."):
                all_chunks: List[Document] = []
                for uploaded_file in uploaded_files:
                    try:
                        filepath = save_uploaded_file(uploaded_file, target_directory=DATA_STORAGE_DIR)
                        chunks = parse_and_chunk_pdf(filepath)
                        all_chunks.extend(chunks)
                    except Exception as e:
                        st.error(f"خطأ في معالجة {uploaded_file.name}: {e}")

                if all_chunks:
                    added_count = add_documents_safely(all_chunks)
                    st.success(f"تمت معالجة {added_count} جزء وإضافتها بنجاح.")
                else:
                    st.warning("لم يتم استخراج أي بيانات صالحة للتحليل. ⚠️")


# 2. اللوحة الرئيسية (Main Evaluation Area)
st.title("🎯 المساعد الذكي لتقييم السير الذاتية (HR Evaluation Assistant)")
st.markdown("أداة متقدمة لمسؤولي التوظيف لتحليل مؤهلات المرشحين.")

hr_query = st.text_area("اطرح سؤال التقييم الوظيفي:", height=100)
submit_query = st.button("🔎 تحليل وتقييم", type="primary")

if submit_query:
    if not hf_keys:
        st.error("يرجى إدخال مفتاح Hugging Face API أولاً.")
    elif not hr_query or not hr_query.strip():
        st.warning("يرجى كتابة سؤال.")
    elif not is_vector_store_initialized(PERSIST_DIRECTORY):
        st.error("قاعدة البيانات فارغة.")
    else:
        with st.spinner("جاري البحث والتحليل..."):
            try:
                raw_matches = query_similar_documents(hr_query, top_k=top_k_slider)
                matched_chunks = _normalize_retrieved_docs(raw_matches)

                if not matched_chunks:
                    st.session_state.last_evaluation = "المعلومة غير متوفرة في المستندات."
                    st.session_state.last_sources = []
                else:
                    context_str = format_context_string(matched_chunks)
                    active_model = hf_model_input.strip() or HF_MODEL_ID
                    answer_text = invoke_with_key_rotation(
                        api_keys=hf_keys,
                        context_str=context_str,
                        question=hr_query,
                        model_id=active_model,
                        max_new_tokens=max_tokens_slider
                    )
                    st.session_state.last_evaluation = answer_text
                    st.session_state.last_sources = matched_chunks
            except Exception as e:
                st.error(f"خطأ: {e}")

if st.session_state.last_evaluation is not None:
    st.markdown("### 📊 التقييم:")
    st.info(st.session_state.last_evaluation)

    if st.session_state.last_sources:
        with st.expander("📎 المصادر المسترجعة من السير الذاتية"):
            for idx, doc in enumerate(st.session_state.last_sources, start=1):
                meta = doc.metadata or {}
                file_name = meta.get("file_name") or meta.get("source") or "غير محدد"
                page_num = meta.get("page", "غير محدد")
                st.markdown(f"**{idx}. الملف:** `{file_name}` — **الصفحة:** `{page_num}`")
                st.caption(doc.page_content[:400] + ("..." if len(doc.page_content) > 400 else ""))