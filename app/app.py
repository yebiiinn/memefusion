"""
MemeFusion Streamlit Frontend
사용자 친화적인 웹 인터페이스를 제공합니다.
"""
import streamlit as st
import requests
from PIL import Image
import io
from pathlib import Path
import tempfile
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

try:
    import cv2
    import numpy as np
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False

# 페이지 설정
st.set_page_config(
    page_title="MemeFusion - Face Swap",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 스타일
st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #FF6B6B;
        font-size: 3em;
        font-weight: bold;
        margin-bottom: 0.5em;
    }
    .subtitle {
        text-align: center;
        color: #4ECDC4;
        font-size: 1.2em;
        margin-bottom: 2em;
    }
    .success-box {
        background-color: #D4EDDA;
        border: 1px solid #C3E6CB;
        border-radius: 5px;
        padding: 1em;
        margin: 1em 0;
    }
    .error-box {
        background-color: #F8D7DA;
        border: 1px solid #F5C6CB;
        border-radius: 5px;
        padding: 1em;
        margin: 1em 0;
    }
</style>
""", unsafe_allow_html=True)

# API 설정
BACKEND_URL = "http://127.0.0.1:8000"

# 세션 상태 초기화
if 'result_image' not in st.session_state:
    st.session_state.result_image = None
if 'template_id' not in st.session_state:
    st.session_state.template_id = None
if 'result_video_bytes' not in st.session_state:
    st.session_state.result_video_bytes = None


def get_templates():
    """백엔드에서 사용 가능한 템플릿 목록을 가져옵니다."""
    try:
        response = requests.get(f"{BACKEND_URL}/templates/")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def get_hints():
    """사용 가능한 힌트 목록을 가져옵니다."""
    try:
        response = requests.get(f"{BACKEND_URL}/templates/hints/available")
        if response.status_code == 200:
            data = response.json()
            return data.get('hints', {})
        return {}
    except:
        return {
            "funny": "distracted_boyfriend",
            "ending": "today_is_over",
            "serious": "is_this_a_pigeon"
        }


def main():
    # 헤더
    st.markdown('<h1 class="main-title">🎭 MemeFusion</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Transform your face into legendary memes!</p>', unsafe_allow_html=True)
    
    # 변수 초기화
    meme_template_file = None
    template_id = "auto"
    user_hint = "funny"
    
    # 사이드바
    with st.sidebar:
        st.header("⚙️ Settings")
        # 백엔드 URL 설정 (포트 변경 시 여기에서 조정)
        backend_url_input = st.text_input(
            "Backend URL",
            value=BACKEND_URL,
            help="e.g., http://127.0.0.1:8500"
        )
        if backend_url_input and backend_url_input.strip():
            # 전역 설정 업데이트
            globals()['BACKEND_URL'] = backend_url_input.strip()
        
        # 모드 선택
        mode = st.radio(
            "Selection Mode",
            [
                "🎯 Manual (Choose Template)",
                "📤 Upload Meme Template",
                "🧠 Natural Language (Free Text)",
                "🎬 Video Face Swap (beta)"
            ],
            help="Choose how to select meme template"
        )
        
        st.markdown("---")
        
        # 옵션
        st.subheader("🎨 Options")
        caption = st.text_input(
            "Caption (Optional)",
            placeholder="Enter your caption here...",
            help="Add a custom caption to your meme"
        )
        
        add_watermark = st.checkbox("Add Watermark", value=True)
        max_size = st.slider("Max Image Size", 512, 2048, 1024, 128)
        
        st.markdown("---")
        
        # 정보
        st.subheader("ℹ️ About")
        st.info(
            "MemeFusion uses AI-powered face-swap technology to create "
            "personalized memes. Upload a clear photo of your face for best results!"
        )
    
    # 메인 컨텐츠
    col1, col2 = st.columns(2)
    
    with col1:
        st.header("📤 Upload Your Photo")
        uploaded_file = st.file_uploader(
            "Choose an image...",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a clear photo with visible face",
            key="user_photo"
        )
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Your Photo", use_column_width=True)
    
    with col2:
        st.header("🎬 Select Meme Style")
        
        # 밈 템플릿 직접 업로드 모드
        if mode == "📤 Upload Meme Template":
            meme_template_file = st.file_uploader(
                "Choose a meme template...",
                type=['jpg', 'jpeg', 'png'],
                help="Upload a meme image with a visible face",
                key="meme_template"
            )
            
            # URL 입력 추가 (업로드 대신/추가로 사용 가능)
            template_url = st.text_input(
                "Template Image URL (optional)",
                placeholder="https://example.com/meme.jpg",
                help="Provide a direct image URL if you don't want to upload"
            )
            
            if meme_template_file is not None:
                meme_image = Image.open(meme_template_file)
                st.image(meme_image, caption="Meme Template", use_column_width=True)
                template_id = "uploaded"
                user_hint = "custom"
            elif template_url.strip():
                # URL 사용 시에도 진행 허용
                template_id = "url"
                user_hint = "custom"
                st.info(f"🌐 Using template from URL")
            else:
                template_id = None
                user_hint = "custom"
        
        elif mode == "🧠 Natural Language (Free Text)":
            # 자연어 설명만 사용하여 웹에서 템플릿 검색 (검색어 입력칸 제거)
            nl_hint = st.text_input(
                "Describe your meme in natural language:",
                placeholder="예: 망했어, 행복해",
                help="한글/영어 모두 가능"
            )
            use_search = st.checkbox("Search the web for a template (API key required)", value=False)
            if nl_hint and nl_hint.strip():
                user_hint = nl_hint.strip()
            else:
                user_hint = ""
            if use_search and user_hint:
                template_id = "query"
                st.info("🔎 Will search the web for a template image")
            else:
                template_id = None
        
        elif mode == "🎯 Manual (Choose Template)":
            # 수동 템플릿 선택
            templates = get_templates()
            
            if templates:
                template_options = {t['id']: f"{t['name']} - {t['description']}" for t in templates}
                selected_template = st.selectbox(
                    "Choose template:",
                    options=list(template_options.keys()),
                    format_func=lambda x: template_options[x],
                    help="Select a specific meme template"
                )
                
                template_id = selected_template
                user_hint = "custom"
                
                # 템플릿 미리보기 (파일이 있다면)
                template_path = Path(f"data/templates/{template_id}.jpg")
                if not template_path.exists():
                    template_path = Path(f"data/templates/{template_id}.png")
                
                if template_path.exists():
                    try:
                        template_img = Image.open(template_path)
                        st.image(template_img, caption="Template Preview", use_column_width=True)
                    except:
                        pass
            else:
                st.warning("⚠️ No templates available. Please check backend connection.")
                template_id = "auto"
                user_hint = "funny"
        else:
            # 비디오 얼굴 교체 모드 (beta)
            video_template_file = st.file_uploader(
                "Choose a meme template video...",
                type=['mp4', 'mov', 'gif', 'webm'],
                help="Upload a short meme video (<= 10 seconds). GIFs will be converted to MP4.",
                key="meme_template_video"
            )
            
            # 비디오 미리보기 (첫 프레임 추출)
            if video_template_file is not None:
                if not OPENCV_AVAILABLE:
                    st.info("💡 Video loaded successfully")
                else:
                    try:
                        # 업로드된 파일을 임시 디렉토리에 저장
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                            tmp_file.write(video_template_file.getvalue())
                            tmp_path = tmp_file.name
                        
                        # OpenCV로 비디오 읽기
                        cap = cv2.VideoCapture(tmp_path)
                        
                        if cap.isOpened():
                            # 첫 프레임 읽기
                            ret, frame = cap.read()
                            if ret:
                                # BGR을 RGB로 변환
                                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                                st.image(frame_rgb, caption="📹 Video Preview (First Frame)", use_column_width=True)
                            cap.release()
                        
                        # 임시 파일 삭제
                        os.unlink(tmp_path)
                    except Exception as e:
                        st.warning(f"⚠️ Could not preview video: {str(e)}")
                        st.info("💡 Video will still be processed")
            
            template_id = "uploaded"
            user_hint = "funny"
    
    # 처리 버튼
    st.markdown("---")
    
    col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
    
    with col_btn2:
        process_button = st.button(
            "🎭 Create MemeFusion!",
            type="primary",
            use_container_width=True,
            disabled=(uploaded_file is None)
        )
    
    # 처리 실행
    if process_button and uploaded_file is not None:
        # 업로드 모드에서 템플릿이 없으면 경고
        if mode == "📤 Upload Meme Template" and (template_id is None or 'meme_template_file' not in locals() or meme_template_file is None):
            st.error("❌ Please upload both your photo and a meme template!")
        elif mode == "🎬 Video Face Swap (beta)" and ("video_template_file" not in locals() or video_template_file is None):
            st.error("❌ Please upload a video template (MP4/MOV/GIF)!")
        else:
            with st.spinner('🔄 Creating your meme... This may take a moment...'):
                try:
                    # API 요청 준비
                    files = {
                        'user_image': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
                    }
                    
                    if mode == "🎬 Video Face Swap (beta)":
                        # 비디오 모드: /swap_video 로 호출
                        files['video_template'] = (
                            video_template_file.name,
                            video_template_file.getvalue(),
                            video_template_file.type
                        )
                        data = {
                            'user_hint': user_hint,
                            'video_template_id': 'uploaded'
                        }
                        response = requests.post(
                            f"{BACKEND_URL}/swap_video/",
                            files=files,
                            data=data,
                            timeout=1200
                        )
                    else:
                        # 이미지 모드: /swap 호출
                        # 업로드된 템플릿이 있으면 추가
                        if mode == "📤 Upload Meme Template" and meme_template_file is not None:
                            files['meme_template'] = (meme_template_file.name, meme_template_file.getvalue(), meme_template_file.type)
                        data = {
                            'user_hint': user_hint,
                            'caption': caption,
                            'template_id': template_id,
                            'add_watermark': add_watermark,
                            'max_size': max_size
                        }
                        # Auto 모드의 웹 검색 플래그 전달
                        
                        # URL/검색 사용 시 전달 (Upload 또는 Natural Language)
                        if mode == "📤 Upload Meme Template":
                            data['template_url'] = template_url.strip() if 'template_url' in locals() else ""
                        elif mode == "🧠 Natural Language (Free Text)":
                            # 설명을 검색어로 사용
                            data['template_query'] = user_hint.strip() if user_hint else ""
                        response = requests.post(
                            f"{BACKEND_URL}/swap/",
                            files=files,
                            data=data,
                            timeout=600
                        )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        if result['success']:
                            if mode == "🎬 Video Face Swap (beta)":
                                # 비디오 결과 다운로드 후 표시
                                from pathlib import Path as _Path
                                result_path = result['result_path']
                                filename = _Path(result_path).name
                                video_url = f"{BACKEND_URL}/outputs/{filename}"
                                vid_resp = requests.get(video_url)
                                if vid_resp.status_code == 200:
                                    st.session_state.result_video_bytes = vid_resp.content
                                    st.session_state.result_image = None
                                    st.session_state.template_id = result.get('template_id', 'uploaded')
                                    st.success(f"✅ {result['message']}")
                                else:
                                    st.error("❌ Failed to fetch result video from backend")
                            else:
                                # 결과 이미지 로드
                                result_path = result['result_path']
                                result_image = Image.open(result_path)
                                
                                # 세션에 저장
                                st.session_state.result_video_bytes = None
                                st.session_state.result_image = result_image
                                st.session_state.template_id = result['template_id']
                                
                                st.success(f"✅ {result['message']}")
                                st.balloons()
                        else:
                            st.error(f"❌ {result['message']}")
                    else:
                        st.error(f"❌ API Error: {response.status_code}")
                        
                except requests.exceptions.Timeout:
                    st.error("❌ Request timed out. The image might be too large or the backend is busy.")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    st.info("💡 Make sure the backend server is running: `uvicorn backend.main:app --reload --port 8000`")
    
    # 결과 표시
    if st.session_state.result_video_bytes is not None:
        st.markdown("---")
        st.header("🎉 Your MemeFusion Video!")
        st.video(st.session_state.result_video_bytes)
        st.download_button(
            label="⬇️ Download Video",
            data=st.session_state.result_video_bytes,
            file_name=f"memefusion_{st.session_state.template_id}.mp4",
            mime="video/mp4",
            use_container_width=True
        )
        st.markdown("---")
        st.subheader("🔄 Create Another")
        if st.button("Start Over", use_container_width=True):
            st.session_state.result_video_bytes = None
            st.session_state.template_id = None
            st.rerun()
    elif st.session_state.result_image is not None:
        st.markdown("---")
        st.header("🎉 Your MemeFusion Result!")
        
        col_result1, col_result2 = st.columns([2, 1])
        
        with col_result1:
            st.image(
                st.session_state.result_image,
                caption=f"Result (Template: {st.session_state.template_id})",
                use_column_width=True
            )
        
        with col_result2:
            st.subheader("📥 Download")
            
            # 다운로드 버튼
            buf = io.BytesIO()
            st.session_state.result_image.save(buf, format='PNG')
            byte_im = buf.getvalue()
            
            st.download_button(
                label="⬇️ Download Image",
                data=byte_im,
                file_name=f"memefusion_{st.session_state.template_id}.png",
                mime="image/png",
                use_container_width=True
            )
            
            st.markdown("---")
            
            st.subheader("🔄 Create Another")
            if st.button("Start Over", use_container_width=True):
                st.session_state.result_image = None
                st.session_state.template_id = None
                st.rerun()
    
    # 푸터
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #999;'>"
        "Made with ❤️ using InsightFace & LangChain | "
        "⚠️ For educational purposes only"
        "</p>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

