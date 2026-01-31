# 🦙 Ollama  소득세 챗봇 설치 가이드

## 📋 필수 요구사항
- Python 3.8 이상
- 8GB 이상의 RAM ( 실행용)
- Pinecone API 키

## 🚀 설치 및 실행 방법

### 1. Ollama 설치

#### Windows
1. [Ollama 공식 사이트](https://ollama.ai/download)에서 Windows 버전 다운로드
2. 설치 파일 실행 후 안내에 따라 설치

#### macOS
```bash
# Homebrew 사용
brew install ollama

# 또는 직접 다운로드
curl -fsSL https://ollama.ai/install.sh | sh
```

#### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2.  모델 다운로드
```bash
#  8B 모델 다운로드 (권장)
ollama pull llama3.1

# 더 큰 모델을 원한다면 (더 많은 메모리 필요)
ollama pull llama3.1:70b
```

### 3. Python 패키지 설치
```bash
# 가상환경 생성 (권장)
python -m venv ollama_env
source ollama_env/bin/activate  # Windows: ollama_env\Scripts\activate

# 패키지 설치
pip install -r ollama_requirements.txt
```

### 4. 환경 설정
```bash
# .env 파일 생성
cp ollama_.env.example .env

# .env 파일 편집 (Pinecone API 키 입력)
# PINECONE_API_KEY=your_actual_api_key_here
```

### 5. Ollama 서버 실행
```bash
# Ollama 서버 시작
ollama serve

# 또는 백그라운드에서 실행
nohup ollama serve &
```

### 6. 애플리케이션 실행
```bash
# Streamlit 앱 실행
streamlit run ollama_streamlit_app.py
```

## 🔧 트러블슈팅

### Ollama 서버 연결 실패
```bash
# Ollama 프로세스 확인
ps aux | grep ollama

# 포트 11434 사용 확인
netstat -an | grep 11434

# Ollama 재시작
pkill ollama
ollama serve
```

### 메모리 부족
-  8B 모델: 최소 8GB RAM 필요
- 더 작은 모델 사용: `ollama pull llama3.1:7b`

### 모델 다운로드 실패
```bash
# 다운로드 상태 확인
ollama list

# 모델 재다운로드
ollama rm llama3.1
ollama pull llama3.1
```

## 📊 성능 최적화

### GPU 사용 (NVIDIA)
```bash
# CUDA 설치 후 GPU 버전 Ollama 사용
# 자동으로 GPU 감지하여 사용
```

### 모델 설정 최적화
```python
# ollama_llm.py에서 설정 조정
llm = ChatOllama(
    model="llama3.1",
    temperature=0.1,      # 더 일관된 답변
    num_predict=300,      # 토큰 수 조정
    num_ctx=2048,         # 컨텍스트 크기
)
```

## 🔒 보안 및 프라이버시

### 장점
- 모든 LLM 처리가 로컬에서 실행
- 외부 API 호출 최소화 (Pinecone만 사용)
- 사용자 데이터가 외부로 전송되지 않음

### 주의사항
- Pinecone 벡터 검색은 여전히 클라우드 사용
- 완전한 오프라인 사용을 원하면 로컬 벡터DB 고려

## 📈 모니터링

### 시스템 리소스 확인
```bash
# CPU/메모리 사용량
top -p $(pgrep ollama)

# GPU 사용량 (NVIDIA)
nvidia-smi
```

### 로그 확인
```bash
# Ollama 로그
ollama logs

# Streamlit 앱 로그
# 터미널에서 실행 시 실시간 확인 가능
```

## 💡 사용 팁

1. **첫 실행 시**: 모델 로딩에 시간이 걸립니다
2. **메모리 관리**: 다른 무거운 앱 종료 권장
3. **네트워크**: 빠른 인터넷 연결로 Pinecone 응답 개선
4. **모델 교체**: 다른 모델 시도 가능 (`ollama list` 확인)

## 🆘 문제 해결 연락처
- Ollama 관련: [Ollama GitHub](https://github.com/ollama/ollama)
- LangChain 관련: [LangChain 문서](https://python.langchain.com/)
- 애플리케이션 관련: 개발팀 문의
