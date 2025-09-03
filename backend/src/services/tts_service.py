# TTS 服务模块
import os
import re
import srt
import librosa
import edge_tts
from langchain_text_splitters import RecursiveCharacterTextSplitter
from ..utils.decorators import timeout_thread
from ...config import Config # 导入配置
from typing import List
class TTSService:
    def __init__(self):
        pass

    def _time_to_second(self, time_str: str) -> float:
        """
        将时间字符串（格式示例：00:02:56,512）转换为秒数。
        """
        parts = time_str.split(":")
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds_ms = parts[2].split(",")
        seconds = int(seconds_ms[0])
        milliseconds = int(seconds_ms[1])
        return hours * 3600 + minutes * 60 + seconds + milliseconds / 1000

    def _second_to_time(self, seconds: float) -> str:
        """
        将秒数转换为时间字符串（格式示例：00:02:56,512）。
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milliseconds = round((seconds % 1) * 1000)

        return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"

    def _split_text_for_srt(self, text_segment: str, time_range: str, max_chars_per_line: int = 15) -> list[tuple[str, str]]:
        """
        将文本片段根据时间范围和最大字数切分为多行 SRT 字幕。
        """
        words = text_segment.split(" ")
        valid_words = []

        # 暴力截断过长的单词
        for word in words:
            if len(word) > max_chars_per_line:
                num_chunks = len(word) // max_chars_per_line + 1
                chunk_len = len(word) // num_chunks + 1
                for i in range(num_chunks):
                    if i == num_chunks - 1:
                        valid_words.append(word[chunk_len * i:])
                    else:
                        valid_words.append(word[chunk_len * i : chunk_len * (i + 1)])
            else:
                valid_words.append(word)

        # 合并片段以满足最大字数限制
        current_line = ""
        merged_lines = []
        for i in range(len(valid_words)):
            current_line += valid_words[i]
            if i < len(valid_words) - 1:
                if len(current_line + valid_words[i + 1]) > max_chars_per_line:
                    merged_lines.append(current_line)
                    current_line = ""
                else:
                    continue
            else:
                merged_lines.append(current_line)
                current_line = ""

        # 分配时间戳
        start_time_str, end_time_str = time_range.split("-->")
        float_start_time = self._time_to_second(start_time_str)
        float_end_time = self._time_to_second(end_time_str)
        duration = float_end_time - float_start_time

        srt_lines = []
        current_char_index = 0
        total_chars = sum(len(line) for line in merged_lines)

        if total_chars == 0:
            return []

        for line_text in merged_lines:
            line_char_end_index = current_char_index + len(line_text)

            time_start_offset = (current_char_index / total_chars) * duration
            time_end_offset = (line_char_end_index / total_chars) * duration

            rec_start_time = self._second_to_time(float_start_time + time_start_offset)
            rec_end_time = self._second_to_time(float_start_time + time_end_offset)

            srt_lines.append((f"{rec_start_time} --> {rec_end_time}", line_text))
            current_char_index = line_char_end_index + 1 # +1 for potential space if re-joined

        return srt_lines

    def _save_srt_file(self, filename: str, srt_list: list[tuple[str, str]]):
        """
        将 SRT 列表保存到文件中。
        """
        with open(filename, mode="w", encoding="utf-8") as f:
            for index, (time_str, text_content) in enumerate(srt_list):
                f.write(f"{index + 1}\n")
                f.write(f"{time_str}\n")
                f.write(f"{text_content}\n")
                if index < len(srt_list) - 1:
                    f.write("\n")

    class CustomSubMaker(edge_tts.SubMaker):
        """重写此方法以更好地批量生成字幕"""
        def __init__(self):
            super().__init__()
            self.total_offset = 0

        def reset_feed_offset(self, offset: int):
            """重置总偏移量，用于处理分段音频的字幕时间戳"""
            self.total_offset = offset

        def feed(self, msg: dict) -> None:
            """
            处理 WordBoundary 消息并添加到字幕列表中。
            """
            if msg["type"] != "SentenceBoundary":
                raise ValueError("Invalid message type, expected 'SentenceBoundary'")
            self.cues.append(
                srt.Subtitle(
                    index=len(self.cues) + 1,
                    start=srt.timedelta(microseconds=(msg["offset"] + self.total_offset) / 10),
                    end=srt.timedelta(microseconds=(msg["offset"] + self.total_offset + msg["duration"]) / 10),
                    content=msg["text"],
                )
            )

        def generate_cn_subs(self, text: str) -> str:
            """
            生成中文 WebVTT 格式字幕（此方法在当前 EdgeTTS 流程中可能不再需要，
            因为我们直接从 WordBoundary 生成 SRT）。
            """
            # 此方法在直接从 WordBoundary 生成 SRT 的情况下可能不再需要
            # 保留以防未来需要 WebVTT 格式
            PUNCTUATION = ["，", "。", "！", "？", "；", "：", "”", ",", "!"]

            def clause_split(input_text):
                start = 0
                i = 0
                text_list = []
                while i < len(input_text):
                    if input_text[i] in PUNCTUATION:
                        try:
                            while input_text[i] in PUNCTUATION:
                                i += 1
                        except IndexError:
                            pass
                        text_list.append(input_text[start:i])
                        start = i
                    i += 1
                if start < len(input_text):
                    text_list.append(input_text[start:].strip())
                return text_list

            self.text_list = clause_split(text)
            if len(self.subs) != len(self.offset):
                raise ValueError("subs and offset are not of the same length")
            data = "WEBVTT\r\n\r\n"
            j = 0
            for sub_text in self.text_list:
                sub_text = self.remove_non_chinese_chars(sub_text)
                try:
                    start_time = self.offset[j][0]
                except IndexError:
                    return data
                try:
                    while self.subs[j + 1] in sub_text:
                        j += 1
                except IndexError:
                    pass
                data += edge_tts.submaker.formatter(start_time, self.offset[j][1], sub_text)
                j += 1
            return data

        def merge_cues(self, words: int) -> None:
            """
            Merge cues to reduce the number of cues.

            Args:
                words (int): The number of words to merge.

            Returns:
                None
            """
            if words <= 0:
                raise ValueError("Invalid number of words to merge, expected > 0")

            if len(self.cues) == 0:
                return

            new_cues: List[srt.Subtitle] = []  # type: ignore
            current_cue: srt.Subtitle = self.cues[0]  # type: ignore
            for cue in self.cues[1:]:
                if len(current_cue.content.split()) < words:
                    current_cue = srt.Subtitle(
                        index=current_cue.index,
                        start=current_cue.start,
                        end=cue.end,
                        content=current_cue.content + " " + cue.content,
                    )
                else:
                    new_cues.append(current_cue)
                    current_cue = cue
            new_cues.append(current_cue)
            self.cues = new_cues

        def get_srt(self) -> str:
            """
            Get the SRT formatted subtitles from the SubMaker object.

            Returns:
                str: The SRT formatted subtitles.
            """
            return srt.compose(self.cues)  # type: ignore
    def _split_text_into_chunks(self, text: str, chunk_size: int = 1000) -> list[str]:
        """
        使用 Langchain 的 RecursiveCharacterTextSplitter 将文本分割成小块。
        """
        splitter = RecursiveCharacterTextSplitter(
            separators=["。", "！", "？", "；", "…", "\n", " "], # 增加空格作为分隔符
            chunk_size=chunk_size,
            chunk_overlap=0,
            keep_separator=False,
        )
        return splitter.split_text(text)

    def generate_audio_and_srt(self, text_content: str, audio_output_path: str, srt_output_path: str,
                               voice_name: str = "zh-CN-XiaoxiaoNeural", speech_rate: str = "-9%",
                                proxy: str = None) -> None:
        """
        使用 EdgeTTS 生成音频和 SRT 字幕文件。
        """
        sub_maker = self.CustomSubMaker()
        current_audio_duration_micro = 0

        # 确保音频文件不存在，避免追加错误
        if os.path.exists(audio_output_path):
            os.remove(audio_output_path)

        text_chunks = self._split_text_into_chunks(text_content, chunk_size=100) # 调整 chunk_size 以适应 TTS API 限制

        for chunk in text_chunks:
            @timeout_thread(25) # 为每个 chunk 设置超时
            def get_audio_stream(text_segment, voice, rate, proxy_url):
                communicate = edge_tts.Communicate(text_segment, voice, rate=rate, proxy=proxy_url)
                audio_data_chunks = []
                for stream_chunk in communicate.stream_sync():
                    # print(stream_chunk["type"])
                    if stream_chunk["type"] == "audio":
                        audio_data_chunks.append(stream_chunk["data"])
                    elif stream_chunk["type"] == "SentenceBoundary":
                        # print(stream_chunk)
                        sub_maker.feed(stream_chunk)
                return b"".join(audio_data_chunks)

            for attempt in range(3): # 尝试多次以处理网络或 API 瞬时错误
                try:
                    print(f"Generating audio for chunk: {chunk[:50]}...")
                    audio_segment_data = get_audio_stream(chunk, voice_name, speech_rate, proxy)
                    with open(audio_output_path, "ab") as f:
                        f.write(audio_segment_data)

                    # 更新字幕的全局偏移量
                    # librosa.load 需要文件路径，所以需要先写入临时文件或处理流
                    # 为了简化，这里假设每次写入后，可以计算总时长
                    if os.path.exists(audio_output_path):
                        y, sr = librosa.load(audio_output_path, sr=None)
                        total_duration_seconds = librosa.get_duration(y=y, sr=sr)
                        current_audio_duration_micro = int(total_duration_seconds * 1000 * 10) # 转换为 EdgeTTS 的微秒单位
                        sub_maker.reset_feed_offset(current_audio_duration_micro)
                    break
                except Exception as e:
                    print(f"Error generating audio for chunk (attempt {attempt + 1}): {e}")
                    if attempt == 2:
                        raise # 最后一次尝试失败则抛出异常
                    continue

        # 合并 SRT cues 并保存
        sub_maker.merge_cues(1)
        final_srt_content = sub_maker.get_srt()
        print(f"Final SRT content:\n{final_srt_content}")
        with open(srt_output_path, "w", encoding="utf-8") as file:
            file.write(final_srt_content)

tts_service = TTSService()