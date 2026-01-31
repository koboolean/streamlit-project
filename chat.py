import streamlit as st
import os
from dotenv import load_dotenv
import requests
from llm import get_ai_response_sync, clear_chat_history, get_available_models

# 환경변수 로드
load_dotenv()

def check_ollama_status():
    """Ollama 서버 상태 확인"""
    try:
        response = requests.get("http://localhost:11434/api/version", timeout=3)
        return response.status_code == 200
    except:
        return False

# Streamlit 페이지 설정
st.set_page_config(
    page_title="소득세 AI 상담사",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 소득세 AI 상담사")
st.markdown("**Ollama qwen2.5:14b** 기반 소득세법 전문 상담")
st.markdown("---")

# 사이드바
with st.sidebar:
    st.header("🔧 시스템 상태")

    # 상태 새로고침
    if st.button("🔄 새로고침"):
        st.rerun()

    # Ollama 서버 상태
    if check_ollama_status():
        st.success("✅ Ollama 서버 연결됨")
    else:
        st.error("❌ Ollama 서버 연결 실패")
        st.code("ollama serve")

    # 모델 확인
    models = get_available_models()
    if "qwen2.5:14b" in str(models):
        st.success("✅ qwen2.5:14b 준비됨")
    else:
        st.error("❌ qwen2.5:14b 설치 필요")
        st.code("ollama pull llama3.1")

    # Pinecone API 키
    if os.getenv("PINECONE_API_KEY"):
        st.success("✅ Pinecone API 설정됨")
    else:
        st.error("❌ Pinecone API 키 필요")

    st.markdown("---")

    # 대화 초기화
    if st.button("🗑️ 대화 기록 삭제"):
        clear_chat_history()
        if 'message_list' in st.session_state:
            st.session_state.message_list = []
        st.success("삭제 완료!")
        st.rerun()

# 세션 상태 초기화
if 'message_list' not in st.session_state:
    st.session_state.message_list = []

# 대화 기록 표시
for message in st.session_state.message_list:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력 처리
if user_question := st.chat_input("소득세 관련 질문을 입력하세요"):
    # 사용자 메시지 추가
    with st.chat_message("user"):
        st.markdown(user_question)
    st.session_state.message_list.append({"role": "user", "content": user_question})

    # AI 응답 생성
    with st.chat_message("assistant"):
        with st.spinner("🤖 소득세법을 검토하고 있습니다..."):
            try:
                ai_message = get_ai_response_sync(user_question)
                st.markdown(ai_message)
                st.session_state.message_list.append({"role": "assistant", "content": ai_message})
            except Exception as e:
                error_msg = f"오류가 발생했습니다: {str(e)}\n\n벡터 차원 불일치로 인해 검색 기능에 문제가 있을 수 있습니다."
                st.error(error_msg)
                st.session_state.message_list.append({"role": "assistant", "content": error_msg})
