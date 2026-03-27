import re
import base64
import json
import time
import os
import requests

from utils import *
from cache import *
from .Tts import TTS
from llm_provider import generate_text
from config import *
from status import *
from uuid import uuid4
from constants import *
from typing import List
from moviepy.editor import *
from termcolor import colored
from selenium import webdriver
from moviepy.video.fx.all import crop
from moviepy.config import change_settings
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from moviepy.video.tools.subtitles import SubtitlesClip
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime

# Set ImageMagick Path
change_settings({"IMAGEMAGICK_BINARY": get_imagemagick_path()})


class Douyin:
    """
    Class for Douyin (抖音) Automation.

    This class handles automatic video generation and uploading to Douyin platform.

    Steps to create a Douyin Short Video:
    1. Generate a topic [DONE]
    2. Generate a script [DONE]
    3. Generate metadata (Title, Description, Tags) [DONE]
    4. Generate AI Image Prompts [DONE]
    5. Generate Images based on generated Prompts [DONE]
    6. Convert Text-to-Speech [DONE]
    7. Show images each for n seconds [DONE]
    8. Combine Images with the Text-to-Speech [DONE]
    9. Upload to Douyin [DONE]
    """

    def __init__(
        self,
        account_uuid: str,
        account_nickname: str,
        chrome_profile_path: str,
        niche: str,
        language: str = "中文",
    ) -> None:
        """
        Constructor for Douyin Class.

        Args:
            account_uuid (str): The unique identifier for the Douyin account.
            account_nickname (str): The nickname for the Douyin account.
            chrome_profile_path (str): Path to the Chrome profile that is logged into Douyin.
            niche (str): The niche of the provided Douyin account.
            language (str): The language of the Automation (default: Chinese).

        Returns:
            None
        """
        self._account_uuid: str = account_uuid
        self._account_nickname: str = account_nickname
        self._chrome_profile_path: str = chrome_profile_path
        self._niche: str = niche
        self._language: str = language

        self.images = []

        # Initialize Chrome options
        self.options: Options = Options()

        # Set headless state of browser
        if get_headless():
            self.options.add_argument("--headless=new")

        # Check if Chrome profile path exists
        if not os.path.isdir(self._chrome_profile_path):
            raise ValueError(
                f"Chrome profile path does not exist or is not a directory: {self._chrome_profile_path}"
            )

        # Add Chrome profile
        self.options.add_argument(f"--user-data-dir={self._chrome_profile_path}")

        # Additional options for stability
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])

        # Set the service
        self.service: Service = Service(ChromeDriverManager().install())

        # Initialize the browser
        self.browser: webdriver.Chrome = webdriver.Chrome(
            service=self.service, options=self.options
        )

    @property
    def niche(self) -> str:
        return self._niche

    @property
    def language(self) -> str:
        return self._language

    def generate_response(self, prompt: str, model_name: str = None) -> str:
        return generate_text(prompt, model_name=model_name)

    def generate_topic(self) -> str:
        completion = self.generate_response(
            f"请根据以下领域生成一个具体的短视频主题创意：{self.niche}。只返回一个主题句子，只返回主题内容，不要其他内容。"
        )
        if not completion:
            error("Failed to generate Topic.")
        self.subject = completion
        return completion

    def generate_script(self) -> str:
        sentence_length = get_script_sentence_length()
        prompt = f"""
        请根据视频主题生成一个短视频脚本。
        脚本需要控制在约 {sentence_length} 句话以内。
        直接返回脚本内容，不要有任何额外说明。
        不要以"欢迎观看"等开场白开始。
        不要超过 {sentence_length} 句话，确保每句话简短。
        不要使用任何 Markdown 格式。
        主题：{self.subject}
        语言：{self.language}
        """
        completion = self.generate_response(prompt)
        completion = re.sub(r"\*", "", completion)
        if not completion:
            error("The generated script is empty.")
            return
        if len(completion) > 5000:
            if get_verbose():
                warning("Generated Script is too long. Retrying...")
            return self.generate_script()
        self.script = completion
        return completion

    def generate_metadata(self) -> dict:
        title = self.generate_response(
            f"请为以下短视频主题生成一个吸引人的标题，包含相关话题标签：{self.subject}。标题不超过100个字符。只返回标题。"
        )
        if len(title) > 100:
            if get_verbose():
                warning("Generated Title is too long. Retrying...")
            return self.generate_metadata()
        description = self.generate_response(
            f"请为以下短视频脚本生成一段描述文字：{self.script}。只返回描述内容。"
        )
        tags = self.generate_response(
            f"请为以下短视频主题生成5个相关的话题标签（格式：#话题1 #话题2 ...）：{self.subject}。只返回话题标签。"
        )
        self.metadata = {"title": title, "description": description, "tags": tags}
        return self.metadata

    def generate_prompts(self) -> List[str]:
        n_prompts = max(3, len(self.script) // 3)
        prompt = f"""
        根据短视频主题生成 {n_prompts} 个AI图像生成提示词。
        主题：{self.subject}
        请以JSON字符串数组格式返回，每个提示词应该是一个完整句子。
        使用情感化的形容词使提示词更加详细生动。
        只需要返回JSON数组字符串，不要其他内容。
        示例格式：
        ["图像提示词1", "图像提示词2", "图像提示词3"]
        以下是完整脚本供参考：
        {self.script}
        """
        completion = (
            str(self.generate_response(prompt))
            .replace("```json", "")
            .replace("```", "")
        )
        image_prompts = []
        if "image_prompts" in completion:
            image_prompts = json.loads(completion)["image_prompts"]
        else:
            try:
                image_prompts = json.loads(completion)
            except Exception:
                r = re.compile(r"\[.*\]")
                image_prompts = r.findall(completion)
                if len(image_prompts) == 0:
                    if get_verbose():
                        warning("Failed to generate Image Prompts. Retrying...")
                    return self.generate_prompts()
        if len(image_prompts) > n_prompts:
            image_prompts = image_prompts[: int(n_prompts)]
        self.image_prompts = image_prompts
        success(f"Generated {len(image_prompts)} Image Prompts.")
        return image_prompts

    def _persist_image(self, image_bytes: bytes, provider_label: str) -> str:
        image_path = os.path.join(ROOT_DIR, ".mp", str(uuid4()) + ".png")
        with open(image_path, "wb") as image_file:
            image_file.write(image_bytes)
        if get_verbose():
            info(f' => Wrote image from {provider_label} to "{image_path}"')
        self.images.append(image_path)
        return image_path

    def generate_image_nanobanana2(self, prompt: str) -> str:
        print(f"Generating Image using Nano Banana 2 API: {prompt}")
        api_key = get_nanobanana2_api_key()
        if not api_key:
            error("nanobanana2_api_key is not configured.")
            return None
        base_url = get_nanobanana2_api_base_url().rstrip("/")
        model = get_nanobanana2_model()
        aspect_ratio = get_nanobanana2_aspect_ratio()
        endpoint = f"{base_url}/models/{model}:generateContent"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": {"aspectRatio": aspect_ratio},
            },
        }
        try:
            response = requests.post(
                endpoint,
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=300,
            )
            response.raise_for_status()
            body = response.json()
            candidates = body.get("candidates", [])
            for candidate in candidates:
                content = candidate.get("content", {})
                for part in content.get("parts", []):
                    inline_data = part.get("inlineData") or part.get("inline_data")
                    if not inline_data:
                        continue
                    data = inline_data.get("data")
                    mime_type = inline_data.get("mimeType") or inline_data.get("mime_type", "")
                    if data and str(mime_type).startswith("image/"):
                        image_bytes = base64.b64decode(data)
                        return self._persist_image(image_bytes, "Nano Banana 2 API")
            if get_verbose():
                warning("Nano Banana 2 did not return an image payload.")
            return None
        except Exception as e:
            if get_verbose():
                warning(f"Failed to generate image: {str(e)}")
            return None

    def generate_image(self, prompt: str) -> str:
        return self.generate_image_nanobanana2(prompt)

    def generate_script_to_speech(self, tts_instance: TTS) -> str:
        path = os.path.join(ROOT_DIR, ".mp", str(uuid4()) + ".wav")
        self.script = re.sub(r"[^\w\s.?!]", "", self.script)
        tts_instance.synthesize(self.script, path)
        self.tts_path = path
        if get_verbose():
            info(f' => Wrote TTS to "{path}"')
        return path

    def add_video(self, video: dict) -> None:
        videos = self.get_videos()
        videos.append(video)
        cache = get_douyin_cache_path()
        with open(cache, "r") as file:
            previous_json = json.loads(file.read())
            accounts = previous_json["accounts"]
            for account in accounts:
                if account["id"] == self._account_uuid:
                    account["videos"].append(video)
            with open(cache, "w") as f:
                f.write(json.dumps(previous_json))

    def generate_subtitles(self, audio_path: str) -> str:
        provider = str(get_stt_provider() or "local_whisper").lower()
        if provider == "local_whisper":
            return self.generate_subtitles_local_whisper(audio_path)
        if provider == "third_party_assemblyai":
            return self.generate_subtitles_assemblyai(audio_path)
        warning(f"Unknown stt_provider '{provider}'. Falling back to local_whisper.")
        return self.generate_subtitles_local_whisper(audio_path)

    def generate_subtitles_assemblyai(self, audio_path: str) -> str:
        try:
            import assemblyai as aai
            aai.settings.api_key = get_assemblyai_api_key()
            config = aai.TranscriptionConfig()
            transcriber = aai.Transcriber(config=config)
            transcript = transcriber.transcribe(audio_path)
            subtitles = transcript.export_subtitles_srt()
            srt_path = os.path.join(ROOT_DIR, ".mp", str(uuid4()) + ".srt")
            with open(srt_path, "w") as file:
                file.write(subtitles)
            return srt_path
        except Exception as e:
            if get_verbose():
                warning(f"Failed to generate subtitles with AssemblyAI: {e}")
            return self.generate_subtitles_local_whisper(audio_path)

    def _format_srt_timestamp(self, seconds: float) -> str:
        total_millis = max(0, int(round(seconds * 1000)))
        hours = total_millis // 3600000
        minutes = (total_millis % 3600000) // 60000
        secs = (total_millis % 60000) // 1000
        millis = total_millis % 1000
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def generate_subtitles_local_whisper(self, audio_path: str) -> str:
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            error("Local STT selected but 'faster-whisper' is not installed.")
            raise
        model = WhisperModel(
            get_whisper_model(),
            device=get_whisper_device(),
            compute_type=get_whisper_compute_type(),
        )
        segments, _ = model.transcribe(audio_path, vad_filter=True)
        lines = []
        for idx, segment in enumerate(segments, start=1):
            start = self._format_srt_timestamp(segment.start)
            end = self._format_srt_timestamp(segment.end)
            text = str(segment.text).strip()
            if not text:
                continue
            lines.append(str(idx))
            lines.append(f"{start} --> {end}")
            lines.append(text)
            lines.append("")
        subtitles = "\n".join(lines)
        srt_path = os.path.join(ROOT_DIR, ".mp", str(uuid4()) + ".srt")
        with open(srt_path, "w", encoding="utf-8") as file:
            file.write(subtitles)
        return srt_path

    def combine(self) -> str:
        combined_image_path = os.path.join(ROOT_DIR, ".mp", str(uuid4()) + ".mp4")
        threads = get_threads()
        tts_clip = AudioFileClip(self.tts_path)
        max_duration = tts_clip.duration
        req_dur = max_duration / len(self.images) if self.images else max_duration
        generator = lambda txt: TextClip(
            txt,
            font=os.path.join(get_fonts_dir(), get_font()),
            fontsize=100,
            color="#FFFF00",
            stroke_color="black",
            stroke_width=5,
            size=(1080, 1920),
            method="caption",
        )
        print(colored("[+] Combining images...", "blue"))
        clips = []
        tot_dur = 0
        while tot_dur < max_duration:
            for image_path in self.images:
                clip = ImageClip(image_path)
                clip.duration = req_dur
                clip = clip.set_fps(30)
                if round((clip.w / clip.h), 4) < 0.5625:
                    if get_verbose():
                        info(f" => Resizing Image: {image_path} to 1080x1920")
                    clip = crop(clip, width=clip.w, height=round(clip.w / 0.5625),
                               x_center=clip.w / 2, y_center=clip.h / 2)
                else:
                    if get_verbose():
                        info(f" => Resizing Image: {image_path} to 1920x1080")
                    clip = crop(clip, width=round(0.5625 * clip.h), height=clip.h,
                               x_center=clip.w / 2, y_center=clip.h / 2)
                clip = clip.resize((1080, 1920))
                clips.append(clip)
                tot_dur += clip.duration
        if not clips:
            error("No video clips generated!")
            return None
        final_clip = concatenate_videoclips(clips)
        final_clip = final_clip.set_fps(30)
        random_song = choose_random_song()
        subtitles = None
        try:
            subtitles_path = self.generate_subtitles(self.tts_path)
            equalize_subtitles(subtitles_path, 10)
            subtitles = SubtitlesClip(subtitles_path, generator)
            subtitles.set_pos(("center", "center"))
        except Exception as e:
            warning(f"Failed to generate subtitles: {e}")
        random_song_clip = AudioFileClip(random_song).set_fps(44100)
        random_song_clip = random_song_clip.fx(afx.volumex, 0.1)
        comp_audio = CompositeAudioClip([tts_clip.set_fps(44100), random_song_clip])
        final_clip = final_clip.set_audio(comp_audio)
        final_clip = final_clip.set_duration(tts_clip.duration)
        if subtitles is not None:
            final_clip = CompositeVideoClip([final_clip, subtitles])
        final_clip.write_videofile(combined_image_path, threads=threads)
        success(f'Wrote Video to "{combined_image_path}"')
        return combined_image_path

    def generate_video(self, tts_instance: TTS) -> str:
        self.generate_topic()
        self.generate_script()
        self.generate_metadata()
        self.generate_prompts()
        for prompt in self.image_prompts:
            self.generate_image(prompt)
        self.generate_script_to_speech(tts_instance)
        path = self.combine()
        if get_verbose():
            info(f" => Generated Video: {path}")
        self.video_path = os.path.abspath(path)
        return path

    def get_user_id(self) -> str:
        driver = self.browser
        driver.get("https://creator.douyin.com/creator-micro/home")
        time.sleep(3)
        try:
            current_url = driver.current_url
            if "creator" in current_url:
                self.user_id = current_url.split("/")[-1]
            else:
                self.user_id = self._account_uuid
        except:
            self.user_id = self._account_uuid
        return self.user_id

    def upload_video(self) -> bool:
        try:
            self.get_user_id()
            driver = self.browser
            verbose = get_verbose()
            driver.get(DOUYIN_UPLOAD_URL)
            time.sleep(3)
            if verbose:
                info(" => Waiting for upload page to load...")
            upload_success = False
            upload_selectors = [
                (By.CSS_SELECTOR, DOUYIN_UPLOAD_SELECTOR),
                (By.XPATH, DOUYIN_UPLOAD_XPATH),
                (By.TAG_NAME, "input"),
            ]
            for selector_type, selector in upload_selectors:
                try:
                    if selector_type == By.CSS_SELECTOR:
                        upload_area = driver.find_element(By.CSS_SELECTOR, selector)
                    elif selector_type == By.XPATH:
                        upload_area = driver.find_element(By.XPATH, selector)
                    else:
                        upload_area = driver.find_element(By.TAG_NAME, selector)
                    try:
                        file_input = upload_area.find_element(By.TAG_NAME, "input")
                    except:
                        file_input = upload_area
                    file_input.send_keys(self.video_path)
                    upload_success = True
                    if verbose:
                        info(" => File input found!")
                    break
                except Exception as e:
                    if verbose:
                        warning(f" => Selector failed: {str(e)}")
                    continue
            if not upload_success:
                try:
                    driver.execute_script(DOUYIN_JS_UPLOAD_TRIGGER)
                    inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
                    for inp in inputs:
                        if inp.is_displayed():
                            inp.send_keys(self.video_path)
                            upload_success = True
                            break
                except Exception as e:
                    if verbose:
                        warning(f" => JS upload trigger failed: {str(e)}")
            if not upload_success:
                error("Failed to find file upload input on Douyin")
                return False
            if verbose:
                info(" => Waiting for video to upload...")
            time.sleep(DOUYIN_UPLOAD_WAIT_TIME)
            if verbose:
                info("\t=> Setting title...")
            try:
                title_input = driver.find_element(By.CSS_SELECTOR, DOUYIN_TITLE_SELECTOR)
                title_input.click()
                time.sleep(0.5)
                title_input.clear()
                full_title = f"{self.metadata['title']}\n{self.metadata['tags']}"
                title_input.send_keys(full_title)
            except Exception as e:
                if verbose:
                    warning(f" => Could not set title: {str(e)}")
                try:
                    title_inputs = driver.find_elements(By.TAG_NAME, "textarea")
                    for inp in title_inputs:
                        if inp.is_displayed() and inp.is_enabled():
                            inp.click()
                            time.sleep(0.5)
                            inp.clear()
                            full_title = f"{self.metadata['title']}\n{self.metadata['tags']}"
                            inp.send_keys(full_title)
                            break
                except:
                    pass
            time.sleep(1)
            if verbose:
                info("\t=> Setting description...")
            try:
                desc_input = driver.find_element(By.CSS_SELECTOR, DOUYIN_DESC_SELECTOR)
                if desc_input.is_displayed():
                    desc_input.click()
                    time.sleep(0.5)
                    desc_input.clear()
                    desc_input.send_keys(self.metadata["description"])
            except Exception as e:
                if verbose:
                    warning(f" => Could not set description: {str(e)}")
            time.sleep(1)
            if verbose:
                info("\t=> Looking for publish button...")
            try:
                publish_selectors = [
                    DOUYIN_PUBLISH_SELECTOR,
                    "//button[contains(text(), '发布')]",
                    "//button[contains(text(), '发布作品')]",
                ]
                for selector in publish_selectors:
                    try:
                        if selector.startswith("//"):
                            publish_btn = driver.find_element(By.XPATH, selector)
                        else:
                            publish_btn = driver.find_element(By.CSS_SELECTOR, selector)
                        if publish_btn.is_displayed() and publish_btn.is_enabled():
                            if verbose:
                                info("\t=> Clicking publish button...")
                            publish_btn.click()
                            time.sleep(2)
                            break
                    except:
                        continue
            except Exception as e:
                if verbose:
                    warning(f" => Could not find publish button: {str(e)}")
            time.sleep(3)
            try:
                driver.get("https://creator.douyin.com/creator-micro/content")
                time.sleep(2)
                video_links = driver.find_elements(By.CSS_SELECTOR, DOUYIN_VIDEO_LINK_SELECTOR)
                if video_links:
                    first_video = video_links[0]
                    href = first_video.get_attribute("href")
                    if href:
                        self.uploaded_video_url = href
                    else:
                        self.uploaded_video_url = DOUYIN_BASE_URL + "/video/" + str(uuid4())
                else:
                    self.uploaded_video_url = DOUYIN_BASE_URL
            except Exception as e:
                if verbose:
                    warning(f" => Could not get video URL: {str(e)}")
                self.uploaded_video_url = DOUYIN_BASE_URL
            if verbose:
                success(f" => Video uploaded to Douyin: {self.uploaded_video_url}")
            self.add_video({
                "title": self.metadata["title"],
                "description": self.metadata["description"],
                "tags": self.metadata.get("tags", ""),
                "url": self.uploaded_video_url,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
            driver.quit()
            return True
        except Exception as e:
            error(f"Upload failed: {str(e)}")
            try:
                self.browser.quit()
            except:
                pass
            return False

    def get_videos(self) -> List[dict]:
        if not os.path.exists(get_douyin_cache_path()):
            with open(get_douyin_cache_path(), "w") as file:
                json.dump({"videos": []}, file, indent=4)
            return []
        try:
            with open(get_douyin_cache_path(), "r") as file:
                previous_json = json.loads(file.read())
                if "accounts" not in previous_json:
                    previous_json = {"accounts": []}
                    with open(get_douyin_cache_path(), "w") as f:
                        json.dump(previous_json, f, indent=4)
        except:
            with open(get_douyin_cache_path(), "w") as file:
                json.dump({"accounts": []}, file, indent=4)
            return []
        videos = []
        with open(get_douyin_cache_path(), "r") as file:
            previous_json = json.loads(file.read())
            accounts = previous_json.get("accounts", [])
            for account in accounts:
                if account["id"] == self._account_uuid:
                    videos = account.get("videos", [])
        return videos
