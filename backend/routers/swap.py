"""
Face Swap Router
얼굴 교체 API를 제공합니다.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pathlib import Path
from uuid import uuid4
from pydantic import BaseModel
from typing import Optional
import traceback
import requests
import os
import random

from agents.pipeline import run_pipeline, run_pipeline_with_template_id

router = APIRouter()

# 출력 디렉토리
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class SwapResponse(BaseModel):
    """얼굴 교체 응답 모델"""
    success: bool
    result_path: str
    template_id: str
    message: str


@router.post("/", response_model=SwapResponse)
async def swap_face(
    user_image: UploadFile = File(..., description="사용자 얼굴 이미지"),
    user_hint: str = Form("funny", description="밈 분위기 힌트 (funny, serious, ending, etc.)"),
    caption: str = Form("", description="추가할 자막 (선택)"),
    template_id: str = Form("auto", description="템플릿 ID (auto/Manual ID/url/uploaded)"),
    add_watermark: bool = Form(True, description="워터마크 추가 여부"),
    max_size: int = Form(1024, description="최대 이미지 크기"),
    meme_template: Optional[UploadFile] = File(None, description="업로드된 밈 템플릿 (선택)"),
    template_url: str = Form("", description="템플릿 이미지 URL (선택)"),
    template_query: str = Form("", description="웹에서 템플릿을 검색하기 위한 쿼리 (선택)"),
    auto_use_search: bool = Form(False, description="Auto 모드에서 웹 검색 사용 여부")
):
    """
    사용자 얼굴을 밈 템플릿과 교체합니다.
    
    Args:
        user_image: 업로드할 사용자 얼굴 이미지
        user_hint: 밈 분위기 (예: "funny", "serious")
        caption: 추가할 자막 (선택)
        template_id: 특정 템플릿 ID (선택, "auto"면 자동 선택)
        add_watermark: 워터마크 추가 여부
        max_size: 최대 이미지 크기
        
    Returns:
        SwapResponse: 처리 결과 정보
    """
    # 고유 ID 생성
    uid = uuid4().hex
    
    try:
        # 1. 사용자 이미지 저장
        src_path = OUTPUT_DIR / f"{uid}_src.jpg"
        with open(src_path, "wb") as f:
            content = await user_image.read()
            f.write(content)
        
        print(f"\n📥 Received user image: {user_image.filename}")
        print(f"💾 Saved to: {src_path}")
        
        # 2. 업로드된 템플릿 처리
        uploaded_template_path = None
        if template_id == "uploaded" and meme_template is not None:
            uploaded_template_path = OUTPUT_DIR / f"{uid}_template.jpg"
            with open(uploaded_template_path, "wb") as f:
                template_content = await meme_template.read()
                f.write(template_content)
            print(f"📥 Received meme template: {meme_template.filename}")
            print(f"💾 Saved to: {uploaded_template_path}")
        elif template_id == "url" and template_url:
            # URL로부터 템플릿 다운로드
            try:
                print(f"🌐 Downloading template from URL: {template_url}")
                r = requests.get(template_url, timeout=30, headers={"User-Agent": "MemeFusion/1.0"})
                r.raise_for_status()
                uploaded_template_path = OUTPUT_DIR / f"{uid}_template_url.jpg"
                with open(uploaded_template_path, "wb") as f:
                    f.write(r.content)
                print(f"💾 Downloaded template saved to: {uploaded_template_path}")
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to download template_url: {e}")
        elif template_id == "query" and template_query:
            # 쿼리로 웹 검색 후 템플릿 다운로드
            try:
                # 한국어 'OOO 짤' 형태로 강화
                q = template_query.strip()
                if q and ("짤" not in q):
                    q = f"{q} 짤"
                sel = _select_face_image(q)
                if not sel or not sel[0] or not sel[1]:
                    raise ValueError("No image found from providers")
                image_url, image_bytes = sel
                print(f"🔎 Found image URL (with face): {image_url}")
                uploaded_template_path = OUTPUT_DIR / f"{uid}_template_query.jpg"
                with open(uploaded_template_path, "wb") as f:
                    f.write(image_bytes)
                print(f"💾 Downloaded template saved to: {uploaded_template_path}")
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to search/download template_query: {e}")
        
        # 3. 얼굴 교체 수행
        if template_id in ("uploaded", "url", "query") and uploaded_template_path:
            # 업로드된 템플릿 사용
            from agents.faceswap import swap_user_to_template
            from agents.finalizer import finalize
            
            swapped_img = swap_user_to_template(str(src_path), str(uploaded_template_path))
            final_img = finalize(
                swapped_img,
                caption=caption,
                add_wm=add_watermark,
                max_size=max_size
            )
            selected_template = "uploaded_template"
        elif template_id == "auto":
            # Auto: 우선 웹 검색 사용(요청 플래그 또는 환경 플래그), 실패 시 로컬 파이프라인
            use_search = auto_use_search or os.getenv("AUTO_USE_WEB_SEARCH", "false").lower() in ("1", "true", "yes")
            if use_search and user_hint:
                try:
                    q = user_hint.strip()
                    if q and ("짤" not in q):
                        q = f"{q} 짤"
                    sel = _select_face_image(q)
                    if sel and sel[0] and sel[1]:
                        image_url, image_bytes = sel
                        print(f"🔎 [AUTO] Found image URL (with face): {image_url}")
                        uploaded_template_path = OUTPUT_DIR / f"{uid}_template_auto.jpg"
                        with open(uploaded_template_path, "wb") as f:
                            f.write(image_bytes)
                        from agents.faceswap import swap_user_to_template
                        from agents.finalizer import finalize
                        swapped_img = swap_user_to_template(str(src_path), str(uploaded_template_path))
                        final_img = finalize(
                            swapped_img,
                            caption=caption,
                            add_wm=add_watermark,
                            max_size=max_size
                        )
                        selected_template = "auto_web"
                    else:
                        raise ValueError("No image found from providers for auto mode")
                except Exception as e:
                    print(f"⚠️ [AUTO] Web search failed: {e}. Falling back to local templates.")
                    final_img, selected_template = run_pipeline(
                        str(src_path),
                        user_hint=user_hint,
                        caption=caption,
                        add_watermark=add_watermark,
                        max_size=max_size
                    )
            else:
                # Selector를 사용한 자동 선택 (로컬 템플릿)
                final_img, selected_template = run_pipeline(
                    str(src_path),
                    user_hint=user_hint,
                    caption=caption,
                    add_watermark=add_watermark,
                    max_size=max_size
                )
        else:
            # 지정된 템플릿 사용
            final_img, selected_template = run_pipeline_with_template_id(
                str(src_path),
                template_id=template_id,
                caption=caption,
                add_watermark=add_watermark,
                max_size=max_size
            )
        
        # 4. 결과 저장
        result_path = OUTPUT_DIR / f"{uid}_result.png"
        final_img.save(result_path)
        
        print(f"💾 Result saved to: {result_path}")
        
        return SwapResponse(
            success=True,
            result_path=str(result_path.resolve()),
            template_id=selected_template,
            message="Face swap completed successfully!"
        )
    
    except ValueError as e:
        # 얼굴을 찾을 수 없는 등의 검증 오류
        error_msg = str(e)
        print(f"❌ Validation error: {error_msg}")
        
        return SwapResponse(
            success=False,
            result_path="",
            template_id="",
            message=f"Failed: {error_msg}"
        )
    
    except Exception as e:
        # 기타 오류
        error_msg = str(e)
        print(f"❌ Unexpected error: {error_msg}")
        print(traceback.format_exc())
        
        return SwapResponse(
            success=False,
            result_path="",
            template_id="",
            message=f"Internal error: {error_msg}"
        )


@router.post("/batch", response_model=dict)
async def swap_faces_batch(
    user_images: list[UploadFile] = File(..., description="여러 사용자 얼굴 이미지"),
    user_hint: str = Form("funny", description="밈 분위기 힌트"),
    captions: str = Form("", description="자막 리스트 (쉼표로 구분)"),
    template_id: str = Form("auto", description="템플릿 ID"),
):
    """
    여러 이미지를 일괄 처리합니다 (확장 기능).
    
    Args:
        user_images: 여러 사용자 이미지
        user_hint: 밈 분위기
        captions: 쉼표로 구분된 자막 리스트
        template_id: 템플릿 ID
        
    Returns:
        dict: 처리 결과 리스트
    """
    caption_list = [c.strip() for c in captions.split(",")] if captions else []
    
    results = []
    
    for i, user_image in enumerate(user_images):
        caption = caption_list[i] if i < len(caption_list) else ""
        
        try:
            # 개별 처리
            result = await swap_face(
                user_image=user_image,
                user_hint=user_hint,
                caption=caption,
                template_id=template_id
            )
            results.append({
                "index": i,
                "filename": user_image.filename,
                "result": result.dict()
            })
        except Exception as e:
            results.append({
                "index": i,
                "filename": user_image.filename,
                "error": str(e)
            })
    
    return {
        "total": len(user_images),
        "results": results
    }


@router.get("/status/{uid}")
async def get_swap_status(uid: str):
    """
    처리 상태를 조회합니다 (비동기 처리용, 확장 기능).
    
    Args:
        uid: 작업 고유 ID
        
    Returns:
        dict: 작업 상태 정보
    """
    result_path = OUTPUT_DIR / f"{uid}_result.png"
    
    if result_path.exists():
        return {
            "status": "completed",
            "result_path": str(result_path.resolve())
        }
    else:
        return {
            "status": "processing or not found"
        }


def _search_image_url(query: str) -> Optional[str]:
    """
    가용한 프로바이더(Bing, SerpAPI, GIPHY, Tenor)에서 이미지 URL을 검색합니다.
    첫 번째로 성공하는 소스의 URL을 반환합니다.
    """
    # 쿼리 강화: 한국어/영어 변형, 'meme/짤' 키워드 조합
    base = (query or "").strip()
    candidates_q = []
    # 감정별 동의어 확장
    anger_ko_triggers = {"화남", "화난", "분노", "짜증", "빡침", "격노"}
    anger_en_triggers = {"angry", "rage", "furious", "mad", "annoyed", "irritated"}
    happy_ko_triggers = {"행복", "기쁨", "기쁜", "해피", "웃음", "방긋"}
    happy_en_triggers = {"happy", "glad", "joy", "delighted", "smile"}
    sad_ko_triggers = {"슬픔", "슬픈", "우울", "서글픔", "눈물"}
    sad_en_triggers = {"sad", "depressed", "melancholy", "crying", "tearful"}
    surprised_ko_triggers = {"놀람", "놀란", "충격", "깜짝", "헉"}
    surprised_en_triggers = {"surprised", "shocked", "astonished", "wow"}
    confused_ko_triggers = {"혼란", "당황", "헷갈림", "뭐지"}
    confused_en_triggers = {"confused", "perplexed", "puzzled"}
    thinking_ko_triggers = {"생각", "고민", "계획", "숙고", "아이디어"}
    thinking_en_triggers = {"thinking", "planning", "considering", "idea"}
    ending_ko_triggers = {"끝", "종료", "마무리", "끝났다", "오늘은"}
    ending_en_triggers = {"the end", "finished", "wrap up", "today is over"}
    funny_ko_triggers = {"재미", "웃긴", "개그", "코미디"}
    funny_en_triggers = {"funny", "humor", "hilarious", "lol"}

    lower_base = base.lower()

    def _triggered(ko_set, en_set):
        return any(k in base for k in ko_set) or any(k in lower_base for k in en_set)

    synonym_bases = [base] if base else []
    if _triggered(anger_ko_triggers, anger_en_triggers):
        synonym_bases += [
            "화난", "분노", "짜증", "빡침", "격노",
            "angry", "rage", "furious", "mad", "annoyed", "irritated",
            # 대표 밈명
            "angry woman cat", "rage meme"
        ]
    if _triggered(happy_ko_triggers, happy_en_triggers):
        synonym_bases += ["행복", "기쁨", "웃음", "해피", "happy", "joy", "smile", "success kid"]
    if _triggered(sad_ko_triggers, sad_en_triggers):
        synonym_bases += ["슬픔", "슬픈", "우울", "sad", "crying", "sad keanu"]
    if _triggered(surprised_ko_triggers, surprised_en_triggers):
        synonym_bases += ["놀람", "놀란", "충격", "깜짝", "surprised", "shocked", "surprised pikachu"]
    if _triggered(confused_ko_triggers, confused_en_triggers):
        synonym_bases += ["혼란", "당황", "헷갈림", "confused", "puzzled", "confused nick young"]
    if _triggered(thinking_ko_triggers, thinking_en_triggers):
        synonym_bases += ["생각", "고민", "계획", "thinking", "planning", "roll safe"]
    if _triggered(ending_ko_triggers, ending_en_triggers):
        synonym_bases += ["마무리", "종료", "끝", "the end", "today is over"]
    if _triggered(funny_ko_triggers, funny_en_triggers):
        synonym_bases += ["재미", "웃긴", "코미디", "funny", "hilarious", "distracted boyfriend"]
    # 쿼리 변형 생성
    for b in synonym_bases:
        if not b:
            continue
        candidates_q += [
            f"{b} 짤",
            f"{b} 밈",
            f"{b} meme",
            f"{b} reaction meme",
            f"{b} 얼굴 짤",
        ]
    # 중복 제거 유지 순서
    seen = set()
    q_variants = []
    for q in candidates_q:
        if q not in seen:
            seen.add(q)
            q_variants.append(q)

    def _is_image_url(url: str) -> bool:
        lower = url.lower()
        return any(lower.endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp"]) or "image" in lower

    def _validate_url(url: str) -> bool:
        try:
            # 빠른 확인: HEAD 후 실패 시 GET 소량
            h = requests.head(url, timeout=8, allow_redirects=True)
            ctype = h.headers.get("Content-Type", "")
            if h.status_code == 200 and ctype.startswith("image/"):
                return True
        except Exception:
            pass
        try:
            r = requests.get(url, timeout=10, stream=True)
            ctype = r.headers.get("Content-Type", "")
            if r.status_code == 200 and ctype.startswith("image/"):
                return True
        except Exception:
            pass
        return False

    def _pick_first_valid(urls):
        shuffled = [u for u in urls if u]
        random.shuffle(shuffled)
        for u in shuffled:
            if not _is_image_url(u):
                continue
            if _validate_url(u):
                return u
        return None

    # 1) Bing Image Search
    bing_key = os.getenv("BING_IMAGE_SEARCH_KEY")
    if bing_key and q_variants:
        for q in q_variants:
            try:
                resp = requests.get(
                    "https://api.bing.microsoft.com/v7.0/images/search",
                    params={
                        "q": q,
                        "count": 10,
                        "safeSearch": "Moderate",
                        "mkt": "ko-KR",
                        "imageType": "Photo",
                        "minWidth": 400,
                        "minHeight": 400,
                    },
                    headers={"Ocp-Apim-Subscription-Key": bing_key, "User-Agent": "MemeFusion/1.0"},
                    timeout=15,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    vals = data.get("value") or []
                    urls = [(v.get("contentUrl") or v.get("thumbnailUrl")) for v in vals]
                    picked = _pick_first_valid(urls)
                    if picked:
                        return picked
            except Exception:
                pass
    
    # 2) SerpAPI (Google Images)
    serp_key = os.getenv("SERPAPI_KEY")
    if serp_key and q_variants:
        for q in q_variants:
            try:
                resp = requests.get(
                    "https://serpapi.com/search.json",
                    params={"engine": "google_images", "q": q, "num": 10, "api_key": serp_key},
                    timeout=15,
                    headers={"User-Agent": "MemeFusion/1.0"}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    imgs = data.get("images_results") or []
                    urls = [(i.get("original") or i.get("thumbnail")) for i in imgs]
                    picked = _pick_first_valid(urls)
                    if picked:
                        return picked
            except Exception:
                pass
    
    # 3) GIPHY (GIF)
    giphy_key = os.getenv("GIPHY_API_KEY")
    if giphy_key and q_variants:
        for q in q_variants:
            try:
                resp = requests.get(
                    "https://api.giphy.com/v1/gifs/search",
                    params={"api_key": giphy_key, "q": q, "limit": 5, "rating": "pg"},
                    timeout=15,
                    headers={"User-Agent": "MemeFusion/1.0"}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    res = data.get("data") or []
                    urls = []
                    for item in res:
                        images = item.get("images") or {}
                        # still 프레임 우선
                        urls.append(images.get("original_still", {}).get("url"))
                        urls.append(images.get("downsized_still", {}).get("url"))
                        urls.append(images.get("original", {}).get("url"))
                        urls.append(images.get("downsized", {}).get("url"))
                    picked = _pick_first_valid(urls)
                    if picked:
                        return picked
            except Exception:
                pass
    
    # 4) Tenor (GIF)
    tenor_key = os.getenv("TENOR_API_KEY")
    if tenor_key and q_variants:
        for q in q_variants:
            try:
                resp = requests.get(
                    "https://tenor.googleapis.com/v2/search",
                    params={"key": tenor_key, "q": q, "limit": 5, "client_key": "MemeFusion"},
                    timeout=15,
                    headers={"User-Agent": "MemeFusion/1.0"}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    res = data.get("results") or []
                    urls = []
                    for item in res:
                        medias = item.get("media_formats") or {}
                        # 정적 프리뷰 우선
                        still = medias.get("nanogif") or medias.get("tinygif") or medias.get("gif")
                        if still and still.get("url"):
                            urls.append(still["url"])
                    picked = _pick_first_valid(urls)
                    if picked:
                        return picked
            except Exception:
                pass
    
    return None


def _select_face_image(query: str) -> Optional[tuple[str, bytes]]:
    """
    검색으로 다수 후보를 얻어 얼굴이 검출되는 이미지를 선택합니다.
    Returns: (url, image_bytes) or None
    """
    # 후보 URL 모으기: 각 프로바이더에서 10개 내외 수집
    urls: list[str] = []
    # Bing
    bing_key = os.getenv("BING_IMAGE_SEARCH_KEY")
    if bing_key:
        try:
            resp = requests.get(
                "https://api.bing.microsoft.com/v7.0/images/search",
                params={"q": query, "count": 20, "safeSearch": "Moderate", "mkt": "ko-KR"},
                headers={"Ocp-Apim-Subscription-Key": bing_key, "User-Agent": "MemeFusion/1.0"},
                timeout=15,
            )
            if resp.status_code == 200:
                data = resp.json()
                vals = data.get("value") or []
                urls += [(v.get("contentUrl") or v.get("thumbnailUrl")) for v in vals]
        except Exception:
            pass
    # SerpAPI
    serp_key = os.getenv("SERPAPI_KEY")
    if serp_key:
        try:
            resp = requests.get(
                "https://serpapi.com/search.json",
                params={"engine": "google_images", "q": query, "num": 20, "api_key": serp_key},
                timeout=15,
                headers={"User-Agent": "MemeFusion/1.0"}
            )
            if resp.status_code == 200:
                data = resp.json()
                imgs = data.get("images_results") or []
                urls += [(i.get("original") or i.get("thumbnail")) for i in imgs]
        except Exception:
            pass
    # GIPHY 정적 프레임 위주
    giphy_key = os.getenv("GIPHY_API_KEY")
    if giphy_key:
        try:
            resp = requests.get(
                "https://api.giphy.com/v1/gifs/search",
                params={"api_key": giphy_key, "q": query, "limit": 10, "rating": "pg"},
                timeout=15,
                headers={"User-Agent": "MemeFusion/1.0"}
            )
            if resp.status_code == 200:
                data = resp.json()
                res = data.get("data") or []
                for item in res:
                    images = item.get("images") or {}
                    urls.append(images.get("original_still", {}).get("url"))
                    urls.append(images.get("downsized_still", {}).get("url"))
        except Exception:
            pass
    # Tenor 정적 프리뷰
    tenor_key = os.getenv("TENOR_API_KEY")
    if tenor_key:
        try:
            resp = requests.get(
                "https://tenor.googleapis.com/v2/search",
                params={"key": tenor_key, "q": query, "limit": 10, "client_key": "MemeFusion"},
                timeout=15,
                headers={"User-Agent": "MemeFusion/1.0"}
            )
            if resp.status_code == 200:
                data = resp.json()
                res = data.get("results") or []
                for item in res:
                    medias = item.get("media_formats") or {}
                    still = medias.get("nanogif") or medias.get("tinygif") or medias.get("gif")
                    if still and still.get("url"):
                        urls.append(still["url"])
        except Exception:
            pass

    # 중복 제거
    urls = [u for u in urls if u]
    seen = set()
    dedup_urls = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            dedup_urls.append(u)

    # 얼굴 검출 시도
    try:
        from tools.insight_loader import get_face_analysis
        from PIL import Image
        import io
        import numpy as np
        app = get_face_analysis()
        # 후보 순서를 섞어 다양성 부여
        shuffled_candidates = dedup_urls[:50]
        random.shuffle(shuffled_candidates)
        hits: list[tuple[str, bytes]] = []
        for u in shuffled_candidates:  # 최대 50개까지 검사
            try:
                r = requests.get(u, timeout=10, headers={"User-Agent": "MemeFusion/1.0"})
                if r.status_code != 200:
                    continue
                content_type = r.headers.get("Content-Type", "")
                if not content_type.startswith("image/"):
                    continue
                img = Image.open(io.BytesIO(r.content)).convert("RGB")
                # 간단 리사이즈로 검출 안정화
                w, h = img.size
                if max(w, h) > 1600:
                    scale = 1600 / max(w, h)
                    img = img.resize((int(w*scale), int(h*scale)))
                np_img = np.array(img)
                faces = app.get(np_img)
                if faces:
                    hits.append((u, r.content))
                    # 충분히 수집되면 조기 종료
                    if len(hits) >= 5:
                        break
            except Exception:
                continue
        if hits:
            return random.choice(hits)
    except Exception:
        pass

    return None

