from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from langchain_ollama import OllamaEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_community.chat_message_histories import ChatMessageHistory

from config import answer_examples

# 전역 채팅 히스토리 저장소
chat_history_store = {}

model = "qwen2.5:14b"

def get_session_history(session_id="abc123"):
    """세션별 채팅 히스토리 관리"""
    if session_id not in chat_history_store:
        chat_history_store[session_id] = ChatMessageHistory()
    return chat_history_store[session_id]


def get_retriever():
    """문서 검색기 초기화"""
    try:
        embedding = OllamaEmbeddings(model=model)
        index_name = 'tax-markdown-index'  # 새 인덱스 이름
        database = PineconeVectorStore.from_existing_index(
            index_name=index_name,
            embedding=embedding
        )
        return database.as_retriever(search_kwargs={
            'k': 12,  # 더 많은 관련 문서 검색
            'score_threshold': 0.7  # 유사도 점수 임계값 (더 관련성 높은 문서만)
        })
    except Exception as e:
        print(f"Pinecone 연결 오류 (차원 불일치 가능성): {e}")
        return None


def get_llm():
    """Ollama LLM 초기화"""
    return ChatOllama(
        model=model,
        temperature=0.1,
        num_predict=500,
    )


def get_dictionary_chain():
    """용어 변환 체인"""
    def transform_question(input_dict):
        if isinstance(input_dict, dict):
            question = input_dict.get("question", "")
        else:
            question = str(input_dict)

        # 포괄적 용어 변환
        transformed = question

        # 사람 관련
        people_terms = ["직장인", "회사원", "근로자", "사원", "임직원", "직원"]
        for term in people_terms:
            if term in transformed:
                transformed = transformed.replace(term, "근로자")

        # 소득 관련
        income_terms = ["월급", "급여", "봉급", "연봉", "임금", "급료"]
        for term in income_terms:
            if term in transformed:
                transformed = transformed.replace(term, "근로소득")

        # 부업 관련
        side_terms = ["부업", "투잡", "사이드", "알바", "아르바이트", "프리랜서"]
        for term in side_terms:
            if term in transformed:
                transformed = transformed.replace(term, "기타소득")

        # 주택 관련
        house_terms = ["집", "아파트", "빌라", "오피스텔", "주택", "매매", "전세"]
        for term in house_terms:
            if term in transformed:
                if "주택" not in transformed:  # 이미 주택이 있으면 중복 방지
                    transformed = transformed.replace(term, "주택", 1)

        return transformed

    return transform_question


def format_chat_history(chat_history):
    """채팅 히스토리를 문자열로 변환"""
    if not chat_history.messages:
        return "이전 대화 없음"

    history_str = ""
    # 최근 6개 메시지만 사용
    recent_messages = chat_history.messages[-6:]

    for msg in recent_messages:
        if hasattr(msg, 'type'):
            if msg.type == "human":
                history_str += f"사용자: {msg.content}\n"
            elif msg.type == "ai":
                history_str += f"AI: {msg.content}\n"

    return history_str if history_str else "이전 대화 없음"


def format_examples():
    """Few-shot 예제를 문자열로 변환"""
    examples_str = ""
    for example in answer_examples:
        examples_str += f"사용자: {example['input']}\n"
        examples_str += f"AI: {example['answer']}\n\n"
    return examples_str


def get_ai_response_sync(user_message, session_id="abc123"):
    """메인 AI 응답 생성 함수"""
    try:
        # 1. 용어 변환
        dictionary_chain = get_dictionary_chain()
        transformed_question = dictionary_chain({"question": user_message})

        # 2. 문서 검색 시도
        retriever = get_retriever()
        if retriever is not None:
            try:
                docs = retriever.invoke(transformed_question)
                context = "\n\n".join([doc.page_content for doc in docs])
            except Exception as e:
                print(f"문서 검색 실패 (벡터 차원 불일치): {e}")
                context = "문서 검색 기능이 일시적으로 사용할 수 없습니다. 기본 세법 지식으로 답변드립니다."
        else:
            context = "문서 검색 기능이 일시적으로 사용할 수 없습니다. 기본 세법 지식으로 답변드립니다."

        # 3. 채팅 히스토리 가져오기
        chat_history = get_session_history(session_id)
        history_str = format_chat_history(chat_history)

        # 4. 예제 가져오기
        examples_str = format_examples()

        # 5. 최종 프롬프트 구성
        final_prompt = f"""
        당신은 국세청 공인 소득세 전문 상담사입니다.
        
        반드시 다음 형식으로 답변하세요:
        1. 핵심 답변을 먼저 명확히 제시
        2. 관련 법조항 정확히 인용 (소득세법 제XX조)
        3. 구체적 금액이나 비율 제시
        4. 실무 처리 방법 안내
        
        답변 규칙:
        - 반드시 구체적 수치나 기준을 포함할 것
        - "소득세법 제XX조에 따르면"으로 시작
        - 애매한 답변 금지, 모르면 "국세청 126번 문의" 안내
        - 최신 세율표나 공제한도 정확히 제시
        
        사용자가 물어본 구체적 질문: {transformed_question}
        
        관련 법령 문서:
        {context}
        
        이전 대화 맥락:
        {history_str}
        
        참고 답변 예시:
        {examples_str}
        
        전문 답변:"""

        # 6. LLM 실행
        llm = get_llm()
        response = llm.invoke(final_prompt)

        # 7. 응답 내용 추출
        if hasattr(response, 'content'):
            answer = response.content
        else:
            answer = str(response)

        # 8. 채팅 히스토리에 추가
        chat_history.add_user_message(user_message)
        chat_history.add_ai_message(answer)

        return answer

    except Exception as e:
        error_msg = f"오류가 발생했습니다: {str(e)}"
        print(f"Error in get_ai_response_sync: {e}")
        return error_msg


def get_ai_response(user_message, session_id="abc123"):
    """스트리밍용 (현재는 동기식과 동일)"""
    return get_ai_response_sync(user_message, session_id)


def clear_chat_history(session_id="abc123"):
    """채팅 히스토리 삭제"""
    if session_id in chat_history_store:
        chat_history_store[session_id].clear()
        return True
    return False


def get_chat_history_summary(session_id="abc123"):
    """채팅 히스토리 요약"""
    if session_id in chat_history_store:
        messages = chat_history_store[session_id].messages
        return [{"type": msg.type, "content": msg.content} for msg in messages[-10:]]
    return []


def check_ollama_connection():
    """Ollama 연결 상태 확인"""
    try:
        llm = get_llm()
        test_response = llm.invoke("안녕하세요")
        return True, "Ollama 연결 성공"
    except Exception as e:
        return False, f"Ollama 연결 실패: {str(e)}"


def get_available_models():
    """사용 가능한 모델 목록"""
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            return [model["name"] for model in models]
        return []
    except Exception as e:
        print(f"모델 목록 조회 실패: {e}")
        return []
