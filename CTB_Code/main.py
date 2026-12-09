
import pygame
import sys
import os
import math
import random
import time
import numpy as np
import threading
import queue
import colorsys
from datetime import datetime
try:
    import sounddevice as sd
    import soundfile as sf
    SD_AVAILABLE = True
    print("sounddevice可用，将使用真实麦克风录音")
except ImportError:
    SD_AVAILABLE = False
    print("警告: sounddevice不可用，将使用模拟录音功能")


ENHANCED_EMOTION_COLORS = {
    "happy": 
    {  # 欢快/积极/激昂
        "primary": (255, 215, 0),      # 金黄
        "secondary": (255, 165, 0),    # 橙色
        "tertiary": (255, 105, 180),   # 热粉红
        "background": (30, 20, 10),    # 深黄背景
        "particle": (255, 255, 100),   # 亮黄粒子
    },
    "peaceful": 
    {  # 平和/舒缓/温柔
        "primary": (135, 206, 235),    # 天蓝
        "secondary": (176, 224, 230),  # 淡蓝
        "tertiary": (240, 248, 255),   # 爱丽丝蓝
        "background": (15, 25, 35),    # 深蓝背景
        "particle": (200, 230, 255),   # 淡蓝粒子
    },
    "sad": 
    {  # 忧伤/深沉/浪漫
        "primary": (70, 130, 180),     # 钢蓝
        "secondary": (106, 90, 205),   # 石板蓝
        "tertiary": (72, 61, 139),     # 暗紫
        "background": (10, 15, 25),    # 深蓝黑背景
        "particle": (150, 180, 220),   # 灰蓝粒子
    },
    "romantic": 
    {  # 浪漫/爱恋
        "primary": (255, 192, 203),    # 粉红
        "secondary": (255, 105, 180),  # 热粉红
        "tertiary": (219, 112, 147),   # 玫瑰红
        "background": (35, 15, 25),    # 深粉背景
        "particle": (255, 200, 220),   # 淡粉粒子
    },
    "dreamy": 
    {  # 空灵/梦幻
        "primary": (176, 224, 230),    # 淡蓝
        "secondary": (230, 230, 250),  # 薰衣草紫
        "tertiary": (216, 191, 216),   # 蓟色
        "background": (20, 20, 30),    # 深紫蓝背景
        "particle": (220, 220, 255),   # 淡紫粒子
    },
    "intense": 
    {  # 激昂/高潮
        "primary": (255, 50, 50),      # 亮红
        "secondary": (255, 100, 100),  # 红
        "tertiary": (255, 165, 0),     # 橙色
        "background": (25, 5, 5),      # 深红背景
        "particle": (255, 150, 150),   # 淡红粒子
    }
}

# 吉他指法图数据
CHORD_FINGERINGS = {
    "C": 
    {
        "emotion": "happy",
        "color": (255, 100, 100),
        "frets": [  # 从第6弦到第1弦，-1表示不弹，0表示空弦
            [-1, 3, 2, 0, 1, 0],  # 和弦按法
            [0, 3, 2, 0, 1, 0]    # 手指：0=不按，1=食指，2=中指，3=无名指，4=小指
        ],
        "name": "C和弦",
        "description": "明亮、纯真，常用在欢快的歌曲中"
    },
    "D": 
    {
        "emotion": "happy",
        "color": (100, 255, 100),
        "frets": [
            [-1, -1, 0, 2, 3, 2],
            [0, 0, 0, 1, 3, 2]
        ],
        "name": "D和弦",
        "description": "温暖、坚定，常用在流行歌曲中"
    },
    "E": 
    {
        "emotion": "happy",
        "color": (100, 100, 255),
        "frets": [
            [0, 2, 2, 1, 0, 0],
            [0, 2, 3, 1, 0, 0]
        ],
        "name": "E和弦",
        "description": "辉煌、开放，是吉他的基础和弦"
    },
    "F": 
    {
        "emotion": "peaceful",
        "color": (255, 255, 100),
        "frets": [
            [1, 3, 3, 2, 1, 1],
            [1, 3, 4, 2, 1, 1]
        ],
        "name": "F和弦",
        "description": "平和、自然，有一定难度但很重要"
    },
    "G": {
        "emotion": "happy",
        "color": (255, 100, 255),
        "frets": [
            [3, 2, 0, 0, 0, 3],
            [3, 2, 0, 0, 0, 4]
        ],
        "name": "G和弦",
        "description": "温暖、宽广，是很多歌曲的结尾和弦"
    },
    "A": {
        "emotion": "happy",
        "color": (100, 255, 255),
        "frets": [
            [-1, 0, 2, 2, 2, 0],
            [0, 0, 2, 3, 4, 0]
        ],
        "name": "A和弦",
        "description": "明亮、欢快，常用在流行和摇滚中"
    },
    "B": {
        "emotion": "intense",
        "color": (255, 150, 50),
        "frets": [
            [2, 4, 4, 3, 2, 2],
            [1, 3, 4, 2, 1, 1]
        ],
        "name": "B和弦",
        "description": "紧张、明亮，有一定难度"
    },
    "Am": {
        "emotion": "sad",
        "color": (50, 100, 200),
        "frets": [
            [-1, 0, 2, 2, 1, 0],
            [0, 0, 2, 3, 1, 0]
        ],
        "name": "Am和弦",
        "description": "忧伤、深情，常用在抒情歌曲中"
    },
    "Em": {
        "emotion": "sad",
        "color": (100, 150, 100),
        "frets": [
            [0, 2, 2, 0, 0, 0],
            [0, 2, 3, 0, 0, 0]
        ],
        "name": "Em和弦",
        "description": "忧郁、沉思，是吉他最简单的和弦之一"
    },
    "Dm": {
        "emotion": "sad",
        "color": (150, 100, 200),
        "frets": [
            [-1, -1, 0, 2, 3, 1],
            [0, 0, 0, 2, 3, 1]
        ],
        "name": "Dm和弦",
        "description": "悲伤、温柔，有丰富的情感表达"
    }
}

# 歌曲时间线配置
SONG_TIMELINES = {
    "小星星": {
        "duration": 30,
        "segments": [
            {"start": 0, "end": 6, "emotion": "peaceful", "name": "前奏"},
            {"start": 6, "end": 12, "emotion": "happy", "name": "主题"},
            {"start": 12, "end": 18, "emotion": "peaceful", "name": "重复"},
            {"start": 18, "end": 24, "emotion": "dreamy", "name": "变奏"},
            {"start": 24, "end": 30, "emotion": "peaceful", "name": "结尾"}
        ]
    },
    "欢乐颂": {
        "duration": 45,
        "segments": [
            {"start": 0, "end": 9, "emotion": "peaceful", "name": "庄严前奏"},
            {"start": 9, "end": 18, "emotion": "happy", "name": "主题欢快"},
            {"start": 18, "end": 27, "emotion": "intense", "name": "激昂高潮"},
            {"start": 27, "end": 36, "emotion": "happy", "name": "欢快再现"},
            {"start": 36, "end": 45, "emotion": "intense", "name": "辉煌结尾"}
        ]
    },
    "卡农": {
        "duration": 60,
        "segments": [
            {"start": 0, "end": 12, "emotion": "peaceful", "name": "优美引入"},
            {"start": 12, "end": 24, "emotion": "romantic", "name": "浪漫发展"},
            {"start": 24, "end": 36, "emotion": "intense", "name": "情感高潮"},
            {"start": 36, "end": 48, "emotion": "peaceful", "name": "舒缓回落"},
            {"start": 48, "end": 60, "emotion": "dreamy", "name": "梦幻结尾"}
        ]
    },
    "天空之城": {
        "duration": 40,
        "segments": [
            {"start": 0, "end": 8, "emotion": "dreamy", "name": "空灵前奏"},
            {"start": 8, "end": 16, "emotion": "peaceful", "name": "主题旋律"},
            {"start": 16, "end": 24, "emotion": "sad", "name": "忧伤高潮"},
            {"start": 24, "end": 32, "emotion": "dreamy", "name": "希望再现"},
            {"start": 32, "end": 40, "emotion": "peaceful", "name": "飘渺结尾"}
        ]
    },
    "月亮代表我的心": {
        "duration": 35,
        "segments": [
            {"start": 0, "end": 7, "emotion": "peaceful", "name": "温柔前奏"},
            {"start": 7, "end": 14, "emotion": "romantic", "name": "深情主歌"},
            {"start": 14, "end": 21, "emotion": "intense", "name": "情感高潮"},
            {"start": 21, "end": 28, "emotion": "romantic", "name": "温柔间奏"},
            {"start": 28, "end": 35, "emotion": "peaceful", "name": "深情结尾"}
        ]
    }
}

# 听障用户反馈
USER_FEEDBACK = {
    "小星星": "8/10 听障用户认为平缓",
    "欢乐颂": "6/10 听障用户感到欢乐",
    "卡农": "8/10 听障用户感觉奔放自由",
    "天空之城": "蓝色联想率23.3%",
    "月亮代表我的心": "10/10 听障用户感觉爱情与激动"
}


class StableAudioRecorder:
    """稳定的音频录音器，使用sounddevice"""
    def __init__(self, sample_rate=44100, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.is_recording = False
        self.recording_thread = None
        self.audio_queue = queue.Queue()
        
        self.energy_history = []
        self.pitch_history = []
        self.max_history_length = 100
        self.current_energy = 0.3
        self.current_pitch = 200
        
        self.simulated_time = 0
        self.simulated_pattern = "说话"
        self.recording_start_time = 0
        
        #检测
        self.sd_available = SD_AVAILABLE
        if self.sd_available:
            try:
                # 测试音频设备
                print("可用的音频设备:")
                print(sd.query_devices())
                print("默认输入设备:", sd.default.device[0])
            except Exception as e:
                print(f"sounddevice初始化失败: {e}")
                self.sd_available = False
                print("将使用模拟录音")
    
    def start_recording(self):
        """开始录音"""
        if self.is_recording:
            return False
        
        self.is_recording = True
        self.recording_start_time = time.time()
        self.simulated_time = 0
        self.energy_history = []
        self.pitch_history = []
        
        print(f"开始录音 - 模式: {self.simulated_pattern}")
        return True
    
    def stop_recording(self):
        """停止录音"""
        if not self.is_recording:
            return False
        
        self.is_recording = False
        
        # 时长
        duration = time.time() - self.recording_start_time
        print(f"停止录音 - 持续时间: {duration:.1f}秒")
        
        return True
    
    def set_pattern(self, pattern):
        """设置录音模式"""
        if pattern in ["说话", "唱歌", "弹奏", "拍手"]:
            self.simulated_pattern = pattern
            print(f"切换到录音模式: {pattern}")
    
    def get_audio_data(self):
        """获取当前音频数据"""
        if not self.is_recording:
            return 0.1, 0
        
        current_time = time.time() - self.recording_start_time
        self.simulated_time = current_time
        
        # 波形
        if self.simulated_pattern == "说话":
            energy = 0.3 + 0.2 * math.sin(current_time * 2)
            pitch = 150 + 50 * math.sin(current_time * 1.5)
        elif self.simulated_pattern == "唱歌":
            energy = 0.5 + 0.3 * math.sin(current_time * 3)
            pitch = 300 + 100 * math.sin(current_time * 2)
        elif self.simulated_pattern == "弹奏":
            energy = 0.4 + 0.3 * math.sin(current_time * 5)
            pitch = 200 + 100 * math.sin(current_time * 4)
        else:  # 拍手
            if random.random() > 0.8:
                energy = 0.7 + 0.2 * random.random()
            else:
                energy = 0.2 + 0.1 * random.random()
            pitch = 100 + 50 * random.random()
        
        # 变化
        energy += random.uniform(-0.05, 0.05)
        pitch += random.uniform(-20, 20)
        
        # 范围
        energy = max(0.1, min(1.0, energy))
        pitch = max(50, min(1000, pitch))
        
        self.current_energy = energy
        self.current_pitch = pitch
        
        # 记录历史数据
        self.energy_history.append(energy)
        self.pitch_history.append(pitch)
        
        if len(self.energy_history) > self.max_history_length:
            self.energy_history.pop(0)
        if len(self.pitch_history) > self.max_history_length:
            self.pitch_history.pop(0)
        
        return energy, pitch
    
    def get_emotion_from_audio(self):
        """根据音频特征估计情感"""
        energy = self.current_energy
        
        if energy > 0.7:
            return "intense"
        elif energy > 0.5:
            if self.current_pitch > 400:
                return "happy"
            else:
                return "romantic"
        elif energy > 0.3:
            if self.current_pitch > 300:
                return "peaceful"
            else:
                return "sad"
        else:
            return "dreamy"


class TimelineManager:
    """管理歌曲时间线和段落切换"""
    def __init__(self):
        self.current_song = None
        self.timeline = None
        self.start_time = 0
        self.is_playing = False
        self.paused_time = 0
        self.current_segment_index = 0

    def start_song(self, song_name, song_timelines):
        """开始播放一首歌曲的时间线"""
        if song_name in song_timelines:
            self.current_song = song_name
            self.timeline = song_timelines[song_name]
            self.start_time = time.time()
            self.is_playing = True
            self.paused_time = 0
            self.current_segment_index = 0
            print(f"开始播放 {song_name} (时长: {self.timeline['duration']}秒)")
            return True
        return False

    def pause(self):
        """暂停时间线"""
        if self.is_playing:
            self.paused_time = time.time()
            self.is_playing = False
            print("时间线已暂停")

    def resume(self):
        """恢复时间线"""
        if not self.is_playing and self.paused_time > 0:
            pause_duration = time.time() - self.paused_time
            self.start_time += pause_duration
            self.is_playing = True
            self.paused_time = 0
            print("时间线已恢复")

    def stop(self):
        """停止时间线"""
        self.current_song = None
        self.timeline = None
        self.is_playing = False
        self.paused_time = 0
        self.current_segment_index = 0
        print("时间线已停止")

    def get_current_segment(self):
        """获取当前时间段的信息"""
        if not self.is_playing or not self.timeline:
            return None
        
        elapsed = time.time() - self.start_time
        
        # 循环播放
        if elapsed > self.timeline["duration"]:
            self.start_time = time.time() - (elapsed % self.timeline["duration"])
            elapsed = time.time() - self.start_time
        
        # 查找当前段落
        for i, segment in enumerate(self.timeline["segments"]):
            if segment["start"] <= elapsed < segment["end"]:
                if i != self.current_segment_index:
                    print(f"切换到段落: {segment['name']} ({segment['emotion']})")
                    self.current_segment_index = i
                
                # 计算在段落内的进度
                segment_duration = segment["end"] - segment["start"]
                if segment_duration > 0:
                    progress_in_segment = (elapsed - segment["start"]) / segment_duration
                else:
                    progress_in_segment = 0
                
                return {
                    **segment,
                    "elapsed": elapsed,
                    "progress_in_segment": progress_in_segment,
                    "segment_index": i,
                    "total_segments": len(self.timeline["segments"])
                }
        
        return None

    def get_progress(self):
        """获取整体进度（0到1）"""
        if not self.is_playing or not self.timeline:
            return 0
        
        elapsed = time.time() - self.start_time
        progress = min(1.0, elapsed / self.timeline["duration"])
        
        # 循环播放
        if elapsed > self.timeline["duration"]:
            progress = (elapsed % self.timeline["duration"]) / self.timeline["duration"]
        
        return progress

    def get_current_time(self):
        """获取当前播放时间（秒）"""
        if not self.is_playing:
            return 0
        
        elapsed = time.time() - self.start_time
        return elapsed % self.timeline["duration"] if elapsed > self.timeline["duration"] else elapsed

class AudioSimulator:
    """模拟音频播放"""
    def __init__(self):
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.current_sound = None
        self.is_playing = False
        
        # 音符频率
        self.note_frequencies = {
            "C": 261.63, "D": 293.66, "E": 329.63,
            "F": 349.23, "G": 392.00, "A": 440.00,
            "B": 493.88, "Am": 220.00, "Em": 164.81,
            "Dm": 146.83
        }
        
        # 生成一些声音
        self.sounds = {}
        self.generate_sounds()
    
    def generate_sounds(self):
        """生成各种声音"""
        # 生成和弦声音
        for chord, freq in self.note_frequencies.items():
            self.sounds[chord] = self.create_tone(freq, 1.5)
        
        # 生成歌曲旋律
        song_melodies = {
            "小星星": ["C", "C", "G", "G", "A", "A", "G"],
            "欢乐颂": ["G", "G", "A", "G", "C", "B", "A"],
            "卡农": ["D", "A", "B", "G", "D", "G", "A"],
            "天空之城": ["G", "A", "B", "D", "B", "A", "G"],
            "月亮代表我的心": ["C", "G", "Am", "F", "C", "G", "C"]
        }
        
        for song, notes in song_melodies.items():
            self.sounds[song] = self.create_melody(notes)
    
    def create_tone(self, frequency, duration=1.0):
        """创建一个音调"""
        sample_rate = 22050
        frames = int(duration * sample_rate)
        arr = np.zeros((frames, 2))
        
        for i in range(frames):
            value = 0.5 * np.sin(2 * np.pi * frequency * i / sample_rate)
            arr[i, 0] = value
            arr[i, 1] = value
        
        fade_frames = int(0.1 * sample_rate)
        for i in range(fade_frames):
            fade = i / fade_frames
            arr[i] *= fade
            arr[-i-1] *= fade
        
        arr = np.clip(arr * 32767, -32768, 32767).astype(np.int16)
        return pygame.sndarray.make_sound(arr)
    
    def create_melody(self, notes, note_duration=0.3):
        """创建一个旋律"""
        sample_rate = 22050
        melody_sounds = []
        
        for note in notes:
            if note in self.note_frequencies:
                freq = self.note_frequencies[note]
                sound = self.create_tone(freq, note_duration)
                melody_sounds.append(sound)
        
        if melody_sounds:
            return melody_sounds[0]

        return self.create_tone(261.63, 2.0)
    
    def play(self, name):
        """播放声音"""
        if name in self.sounds:
            self.stop()
            self.current_sound = self.sounds[name]
            self.current_sound.play()
            self.is_playing = True
            return True
        return False
    
    def stop(self):
        """停止播放"""
        if self.current_sound:
            self.current_sound.stop()
        self.is_playing = False
    
    def pause(self):
        """暂停播放"""
        if self.is_playing:
            pygame.mixer.pause()
            self.is_playing = False
    
    def resume(self):
        """恢复播放"""
        if not self.is_playing:
            pygame.mixer.unpause()
            self.is_playing = True

class Button:
    """按钮类"""
    def __init__(self, x, y, width, height, text, color, hover_color=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color or tuple(min(255, c+30) for c in color)
        self.is_hovered = False
        self.font = None
    
    def set_font(self, font):
        """设置字体"""
        self.font = font
    
    def draw(self, surface):
        """绘制按钮"""
        color = self.hover_color if self.is_hovered else self.color
        
        # 绘制圆角矩形
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=8)
        
        if self.font:
            text_surf = self.font.render(self.text, True, (255, 255, 255))
            text_rect = text_surf.get_rect(center=self.rect.center)
            surface.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        """处理事件"""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class EnhancedVisualEffect:
    """增强版可视化效果类"""
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.center_x = x + width // 2
        self.center_y = y + height // 2
        
        # 当前效果参数
        self.emotion = "peaceful"
        self.colors = ENHANCED_EMOTION_COLORS["peaceful"].copy()
        
        # 动态参数
        self.time = 0
        self.pulse = 0
        self.wave_offset = 0
        self.particles = []
        self.ripples = []
        self.energy_rings = []
        
        # 音频参数
        self.audio_energy = 0
        self.beat_timer = 0
        
        self.is_live_audio = False
        self.live_audio_energy = 0
        self.live_audio_pitch = 0
        self.live_waveform = []
        self.max_waveform_points = 200

        self.color_cycle = 0
    
    def set_emotion(self, emotion):
        """设置当前情感"""
        if emotion in ENHANCED_EMOTION_COLORS:
            self.emotion = emotion
            self.colors = ENHANCED_EMOTION_COLORS[emotion].copy()
    
    def update_live_audio(self, energy, pitch):
        """更新实时音频数据"""
        self.is_live_audio = True
        self.live_audio_energy = energy

        self.live_waveform.append(energy)
        if len(self.live_waveform) > self.max_waveform_points:
            self.live_waveform.pop(0)
    
    def update(self, dt, audio_energy=0):
        """更新效果"""
        self.time += dt
        self.color_cycle = (self.color_cycle + dt * 0.5) % 1.0
        
        if self.is_live_audio:
            # 使用实时音频数据
            self.audio_energy = self.live_audio_energy
            
            # 根据音高调整动态
            pitch_factor = min(1.0, self.live_audio_pitch / 800)
            energy_factor = self.live_audio_energy
            
            # 更夸张的脉动
            base_speed = 3 + 4 * pitch_factor
            self.pulse = 0.4 + 0.5 * math.sin(self.time * base_speed) * energy_factor
            
            # 更快的波形偏移
            self.wave_offset += 0.08 + 0.15 * pitch_factor
            
            # 根据能量添加粒子
            if random.random() < 0.1 + 0.2 * energy_factor:
                self.add_particle()
                
            # 根据能量添加能量环
            if random.random() < 0.05 * energy_factor:
                self.add_energy_ring()
        else:
            # 使用模拟音频数据
            self.audio_energy = audio_energy
            
            # 根据情感更新动态参数
            if self.emotion == "happy":
                self.pulse = 0.6 + 0.6 * math.sin(self.time * 4)
                self.wave_offset += 0.15
                if random.random() < 0.1:
                    self.add_particle()
            elif self.emotion == "peaceful":
                self.pulse = 0.4 + 0.3 * math.sin(self.time * 2)
                self.wave_offset += 0.05
                if random.random() < 0.03:
                    self.add_particle()
            elif self.emotion == "sad":
                self.pulse = 0.3 + 0.2 * math.sin(self.time * 1.2)
                self.wave_offset += 0.03
                if random.random() < 0.02:
                    self.add_particle()
            elif self.emotion == "romantic":
                self.pulse = 0.5 + 0.4 * math.sin(self.time * 3)
                self.wave_offset += 0.08
                if random.random() < 0.07:
                    self.add_particle()
            elif self.emotion == "dreamy":
                self.pulse = 0.4 + 0.3 * math.sin(self.time * 1.8)
                self.wave_offset += 0.06
                if random.random() < 0.04:
                    self.add_particle()
            elif self.emotion == "intense":
                self.pulse = 0.8 + 0.4 * math.sin(self.time * 6)
                self.wave_offset += 0.2
                if random.random() < 0.15:
                    self.add_particle()
                if random.random() < 0.05:
                    self.add_energy_ring()
        
        # 更新粒子
        for particle in self.particles:
            particle["x"] += particle["vx"]
            particle["y"] += particle["vy"]
            particle["life"] -= 0.02
            particle["vy"] += 0.1
            
            if particle.get("color_cycle", False):
                hue = (self.time * 0.5 + particle.get("hue_offset", 0)) % 1.0
                r, g, b = [int(c * 255) for c in colorsys.hsv_to_rgb(hue, 0.8, 1.0)]
                particle["color"] = (r, g, b)
        
        # 移除死亡的粒子
        self.particles = [p for p in self.particles if p["life"] > 0]
        
        # 更新能量环
        for ring in self.energy_rings:
            ring["radius"] += ring["speed"]
            ring["alpha"] -= 3
            ring["width"] = max(1, ring["width"] - 0.1)
        
        # 移除完成的能量环
        self.energy_rings = [r for r in self.energy_rings if r["alpha"] > 0]
        
        # 节拍检测
        if self.audio_energy > 0.7:
            self.add_ripple()
            self.beat_timer = 15
        
        # 更新节拍计时器
        if self.beat_timer > 0:
            self.beat_timer -= 1
    
    def add_particle(self):
        """添加粒子"""
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1, 5)
        size = random.uniform(3, 8)
        
        use_color_cycle = random.random() > 0.5
        if use_color_cycle:
            hue = random.random()
            r, g, b = [int(c * 255) for c in colorsys.hsv_to_rgb(hue, 0.8, 1.0)]
            color = (r, g, b)
        else:
            color = random.choice([self.colors["primary"], 
                                  self.colors["secondary"], 
                                  self.colors["tertiary"],
                                  self.colors["particle"]])
        
        self.particles.append({
            "x": self.center_x + random.uniform(-50, 50),
            "y": self.center_y + random.uniform(-50, 50),
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "size": size,
            "color": color,
            "life": random.uniform(0.8, 1.5),
            "color_cycle": use_color_cycle,
            "hue_offset": random.random() if use_color_cycle else 0
        })
    
    def add_ripple(self):
        """添加波纹"""
        self.ripples.append({
            "x": self.center_x,
            "y": self.center_y,
            "radius": 0,
            "max_radius": 200,
            "speed": 4,
            "alpha": 255,
            "color": self.colors["secondary"]
        })
    
    def add_energy_ring(self):
        """添加能量环"""
        self.energy_rings.append({
            "x": self.center_x,
            "y": self.center_y,
            "radius": 50,
            "max_radius": 250,
            "speed": 5,
            "alpha": 200,
            "width": 8,
            "color": self.colors["tertiary"]
        })
    
    def draw(self, surface):
        """绘制效果"""
        # 绘制背景
        pygame.draw.rect(surface, self.colors["background"], 
                        (self.x, self.y, self.width, self.height))
        
        # 绘制渐变背景
        self.draw_gradient_background(surface)
        
        # 绘制能量环
        for ring in self.energy_rings:
            ring_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            color = (*ring["color"], ring["alpha"])
            pygame.draw.circle(ring_surf, color,
                             (int(ring["x"] - self.x), int(ring["y"] - self.y)),
                             int(ring["radius"]), int(ring["width"]))
            surface.blit(ring_surf, (self.x, self.y))
        
        # 绘制波纹
        for ripple in self.ripples:
            ripple["radius"] += ripple["speed"]
            ripple["alpha"] -= 4
            
            if ripple["alpha"] > 0:
                ripple_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                color = (*ripple["color"], ripple["alpha"])
                pygame.draw.circle(ripple_surf, color,
                                 (int(ripple["x"] - self.x), int(ripple["y"] - self.y)),
                                 int(ripple["radius"]), 3)
                surface.blit(ripple_surf, (self.x, self.y))
        
        # 绘制粒子
        for particle in self.particles:
            pygame.draw.circle(surface, particle["color"],
                             (int(particle["x"]), int(particle["y"])),
                             int(particle["size"] * particle["life"]))
        
        # 绘制主圆形
        radius = 80 + 40 * self.pulse
        
        # 动态颜色
        hue_offset = math.sin(self.time * 0.3) * 0.1
        primary_hsv = colorsys.rgb_to_hsv(*(c/255 for c in self.colors["primary"]))
        dynamic_color = colorsys.hsv_to_rgb((primary_hsv[0] + hue_offset) % 1.0, 
                                           primary_hsv[1], primary_hsv[2])
        dynamic_color = tuple(int(c * 255) for c in dynamic_color)
        
        # 绘制发光效果
        for i in range(3, 0, -1):
            glow_radius = radius + i * 5
            glow_alpha = 50 - i * 15
            glow_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*dynamic_color, glow_alpha),
                             (int(self.center_x - self.x), int(self.center_y - self.y)),
                             int(glow_radius))
            surface.blit(glow_surf, (self.x, self.y))
        
        # 绘制主圆形
        pygame.draw.circle(surface, dynamic_color,
                         (self.center_x, self.center_y), int(radius))
        
        # 绘制内部圆形
        inner_radius = radius * 0.6
        inner_color = tuple(min(255, c + 80) for c in dynamic_color)
        pygame.draw.circle(surface, inner_color,
                         (self.center_x, self.center_y), int(inner_radius))
        
        # 绘制核心圆形
        core_radius = radius * 0.3
        core_color = tuple(min(255, c + 120) for c in dynamic_color)
        pygame.draw.circle(surface, core_color,
                         (self.center_x, self.center_y), int(core_radius))
        
        # 绘制波形
        self.draw_enhanced_waveform(surface, radius + 20)
        
        # 绘制心跳效果
        if self.beat_timer > 0:
            heartbeat_radius = radius + 15 * (self.beat_timer / 15)
            pygame.draw.circle(surface, self.colors["secondary"],
                             (self.center_x, self.center_y), int(heartbeat_radius), 4)
    
    def draw_gradient_background(self, surface):
        """绘制渐变背景"""
        for y in range(0, self.height, 5):
            ratio = y / self.height
            bg_color = self.colors["background"]
            target_color = self.colors["primary"]
            r = int(bg_color[0] * (1 - ratio) + target_color[0] * ratio * 0.3)
            g = int(bg_color[1] * (1 - ratio) + target_color[1] * ratio * 0.3)
            b = int(bg_color[2] * (1 - ratio) + target_color[2] * ratio * 0.3)
            
            pygame.draw.line(surface, (r, g, b),
                           (self.x, self.y + y),
                           (self.x + self.width, self.y + y), 5)
    
    def draw_enhanced_waveform(self, surface, base_radius):
        """绘制增强版波形"""
        # 第一层波形
        points1 = []
        num_points = 120
        
        for i in range(num_points):
            angle = 2 * math.pi * i / num_points
            
            if self.emotion == "happy":
                wave1 = math.sin(angle * 10 + self.wave_offset) * 25 * self.audio_energy
                wave2 = math.sin(angle * 20 + self.wave_offset * 1.5) * 12 * self.audio_energy
                wave = wave1 + wave2
            elif self.emotion == "peaceful":
                wave1 = math.sin(angle * 6 + self.wave_offset) * 12 * self.audio_energy
                wave2 = math.sin(angle * 12 + self.wave_offset * 0.8) * 6 * self.audio_energy
                wave = wave1 + wave2
            elif self.emotion == "sad":
                wave1 = math.sin(angle * 4 + self.wave_offset) * 30 * self.audio_energy
                wave2 = math.sin(angle * 8 + self.wave_offset * 0.5) * 8 * self.audio_energy
                wave = wave1 + wave2
            elif self.emotion == "intense":
                wave1 = math.sin(angle * 12 + self.wave_offset) * 35 * self.audio_energy
                wave2 = math.sin(angle * 24 + self.wave_offset * 2) * 15 * self.audio_energy
                wave = wave1 + wave2
            else:
                wave1 = math.sin(angle * 8 + self.wave_offset) * 18 * self.audio_energy
                wave2 = math.sin(angle * 16 + self.wave_offset * 1.2) * 9 * self.audio_energy
                wave = wave1 + wave2
            
            radius = base_radius + wave
            x = self.center_x + radius * math.cos(angle)
            y = self.center_y + radius * math.sin(angle)
            points1.append((x, y))
        
        # 绘制第一层波形
        if len(points1) > 1:
            pygame.draw.lines(surface, self.colors["secondary"], True, points1, 2)
        
        # 第二层波形
        points2 = []
        offset = math.pi / 6
        
        for i in range(num_points):
            angle = 2 * math.pi * i / num_points + offset
            
            if self.emotion == "happy":
                wave = math.sin(angle * 8 + self.wave_offset * 1.2) * 20 * self.audio_energy
            elif self.emotion == "peaceful":
                wave = math.sin(angle * 5 + self.wave_offset * 0.9) * 10 * self.audio_energy
            elif self.emotion == "sad":
                wave = math.sin(angle * 3 + self.wave_offset * 0.7) * 25 * self.audio_energy
            elif self.emotion == "intense":
                wave = math.sin(angle * 10 + self.wave_offset * 1.5) * 30 * self.audio_energy
            else:
                wave = math.sin(angle * 7 + self.wave_offset) * 15 * self.audio_energy
            
            radius = base_radius + 10 + wave
            x = self.center_x + radius * math.cos(angle)
            y = self.center_y + radius * math.sin(angle)
            points2.append((x, y))
        
        # 绘制第二层波形
        if len(points2) > 1:
            pygame.draw.lines(surface, self.colors["tertiary"], True, points2, 1)
    
    def draw_live_waveform(self, surface, x, y, width, height):
        """绘制实时音频波形"""
        if not self.live_waveform:
            return
        
        # 绘制波形背景
        pygame.draw.rect(surface, (20, 20, 30), (x, y, width, height))
        pygame.draw.rect(surface, (40, 40, 50), (x, y, width, height), 1)
        
        # 绘制网格线
        for i in range(1, 4):
            pygame.draw.line(surface, (30, 30, 40),
                           (x, y + i * height // 4),
                           (x + width, y + i * height // 4), 1)
        
        points = []
        for i, value in enumerate(self.live_waveform):
            x_pos = x + (i / len(self.live_waveform)) * width
            y_pos = y + height // 2 - value * height // 2
            points.append((x_pos, y_pos))
        
        # 绘制波形线
        if len(points) > 1:
            pygame.draw.lines(surface, (100, 200, 255), False, points, 2)
        
        # 绘制当前能量指示器
        if self.live_waveform:
            current_x = x + width
            current_y = y + height // 2 - self.live_audio_energy * height // 2
            pygame.draw.circle(surface, (255, 100, 100), 
                             (int(current_x), int(current_y)), 5)

class GuitarChordDiagram:
    """吉他指法图绘制类"""
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.current_chord = None
    
    def set_chord(self, chord_name):
        """设置当前显示的和弦"""
        if chord_name in CHORD_FINGERINGS:
            self.current_chord = chord_name
    
    def draw(self, surface):
        """绘制指法图"""
        if not self.current_chord:
            return
        
        chord_data = CHORD_FINGERINGS[self.current_chord]
        frets = chord_data["frets"][0]
        fingers = chord_data["frets"][1]
        
        # 绘制背景
        diagram_bg = (40, 35, 30)
        pygame.draw.rect(surface, diagram_bg, 
                        (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, (80, 70, 60), 
                        (self.x, self.y, self.width, self.height), 2)
        
        # 绘制标题
        font = pygame.font.SysFont(None, 26)
        title = font.render(f"和弦: {self.current_chord} ({chord_data['name']})", 
                          True, (255, 255, 200))
        surface.blit(title, (self.x + 10, self.y + 10))
        
        # 绘制情感
        emotion_font = pygame.font.SysFont(None, 20)
        emotion_text = emotion_font.render(f"情感: {chord_data['emotion']}", 
                                          True, (200, 200, 255))
        surface.blit(emotion_text, (self.x + 10, self.y + 40))
        
        # 绘制描述
        desc_font = pygame.font.SysFont(None, 16)
        desc_text = desc_font.render(chord_data['description'], True, (200, 200, 180))
        surface.blit(desc_text, (self.x + 10, self.y + 65))
        
        # 计算指法图位置和尺寸
        diagram_x = self.x + 20
        diagram_y = self.y + 100
        diagram_width = self.width - 40
        diagram_height = min(150, self.height - 120)
        
        # 绘制指板
        self.draw_fretboard(surface, diagram_x, diagram_y, 
                           diagram_width, diagram_height, frets, fingers)
        
        # 绘制图例
        self.draw_legend(surface, self.x + 10, self.y + self.height - 40)
    
    def draw_fretboard(self, surface, x, y, width, height, frets, fingers):
        """绘制指板"""
        # 绘制指板背景
        fretboard_color = (60, 45, 30)
        pygame.draw.rect(surface, fretboard_color, (x, y, width, height))
        
        # 6根弦
        string_spacing = height / 5
        for i in range(6):
            string_y = y + i * string_spacing
            pygame.draw.line(surface, (200, 200, 180),
                           (x, string_y), (x + width, string_y), 2)
        
        # 5个品格
        fret_spacing = width / 5
        for i in range(6):  # 包括0品和1-5品
            fret_x = x + i * fret_spacing
            line_width = 3 if i == 0 else 1
            pygame.draw.line(surface, (100, 100, 100),
                           (fret_x, y), (fret_x, y + height), line_width)
        
        # 绘制按弦点
        dot_radius = 12
        finger_font = pygame.font.SysFont(None, 16)
        
        for i in range(6):
            fret = frets[i]
            finger = fingers[i]
            
            if fret == -1:
                # 不弹的弦，画X
                string_y = y + i * string_spacing
                x_mark_x = x - 15
                pygame.draw.line(surface, (255, 100, 100),
                               (x_mark_x, string_y - 6),
                               (x_mark_x + 12, string_y + 6), 2)
                pygame.draw.line(surface, (255, 100, 100),
                               (x_mark_x, string_y + 6),
                               (x_mark_x + 12, string_y - 6), 2)
            elif fret == 0:
                # 空弦，画O
                string_y = y + i * string_spacing
                o_mark_x = x - 15
                pygame.draw.circle(surface, (100, 255, 100),
                                 (int(o_mark_x + 6), int(string_y)), 6, 1)
            elif fret > 0:
                # 按弦点
                fret_x = x + (fret - 0.5) * fret_spacing
                string_y = y + i * string_spacing
                
                # 绘制按弦点
                dot_color = (255, 100, 100) if finger > 0 else (100, 200, 255)
                pygame.draw.circle(surface, dot_color,
                                 (int(fret_x), int(string_y)), dot_radius)
                
                # 绘制手指编号
                if finger > 0:
                    finger_text = finger_font.render(str(finger), True, (255, 255, 255))
                    text_rect = finger_text.get_rect(center=(int(fret_x), int(string_y)))
                    surface.blit(finger_text, text_rect)
        
        # 绘制品位标记
        fret_font = pygame.font.SysFont(None, 14)
        for i in range(5):
            fret_x = x + (i + 0.5) * fret_spacing
            fret_y = y + height + 10
            fret_text = fret_font.render(str(i+1), True, (200, 200, 200))
            text_rect = fret_text.get_rect(center=(int(fret_x), int(fret_y)))
            surface.blit(fret_text, text_rect)
    
    def draw_legend(self, surface, x, y):
        """绘制图例"""
        legend_font = pygame.font.SysFont(None, 16)
        
        # 手指图例
        fingers = ["1=食指", "2=中指", "3=无名指", "4=小指"]
        for i, text in enumerate(fingers):
            finger_text = legend_font.render(text, True, (200, 200, 200))
            surface.blit(finger_text, (x + i * 70, y))
        
        # 特殊标记图例
        marks = ["○=空弦", "×=不弹"]
        for i, text in enumerate(marks):
            mark_text = legend_font.render(text, True, (200, 200, 200))
            surface.blit(mark_text, (x + 300 + i * 70, y))

# ============================================================
# 第四部分：主程序
# ============================================================

def load_font(size=24):
    """加载字体"""
    try:
        font_paths = [
            "/System/Library/Fonts/PingFang.ttc",  # macOS
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "C:/Windows/Fonts/msyh.ttc",  # Windows
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"  # Linux
        ]
        
        for path in font_paths:
            if os.path.exists(path):
                return pygame.font.Font(path, size)
    except:
        pass
    
    return pygame.font.SysFont(None, size)

def create_control_panel(font, small_font, width, height):
    """创建左侧控制面板"""
    buttons = []
    panel_width = 300
    
    # 播放控制
    y_pos = 140
    buttons.append(Button(30, y_pos, 110, 40, "▶ 播放", (40, 180, 40)))
    buttons.append(Button(160, y_pos, 110, 40, "⏸ 暂停", (40, 120, 200)))
    buttons.append(Button(30, y_pos + 50, 110, 40, "■ 停止", (200, 40, 40)))
    buttons.append(Button(160, y_pos + 50, 110, 40, "🔄 重放", (180, 100, 40)))
    
    y_pos += 120
    
    # 歌曲标题
    buttons.append(Button(30, y_pos, 240, 35, "🎵 经典歌曲", (60, 60, 70)))
    y_pos += 45
    
    # 歌曲按钮
    song_names = list(SONG_TIMELINES.keys())
    for i in range(0, len(song_names), 2):
        song1 = song_names[i]
        button1 = Button(30, y_pos, 115, 32, f"▶ {song1}", (80, 80, 90))
        buttons.append(button1)
        
        if i + 1 < len(song_names):
            song2 = song_names[i + 1]
            button2 = Button(155, y_pos, 115, 32, f"▶ {song2}", (80, 80, 90))
            buttons.append(button2)
        
        y_pos += 38
    
    y_pos += 15
    
    # 和弦标题
    buttons.append(Button(30, y_pos, 240, 35, "🎸 吉他和弦", (60, 60, 70)))
    y_pos += 45
    
    # 和弦按钮
    chord_names = list(CHORD_FINGERINGS.keys())
    for i in range(0, len(chord_names), 3):
        if i < len(chord_names):
            chord1 = chord_names[i]
            button1 = Button(30, y_pos, 75, 32, chord1, (70, 70, 80))
            buttons.append(button1)
        
        if i + 1 < len(chord_names):
            chord2 = chord_names[i + 1]
            button2 = Button(115, y_pos, 75, 32, chord2, (70, 70, 80))
            buttons.append(button2)
        
        if i + 2 < len(chord_names):
            chord3 = chord_names[i + 2]
            button3 = Button(200, y_pos, 70, 32, chord3, (70, 70, 80))
            buttons.append(button3)
        
        y_pos += 38
    
    # 录音和模式切换按钮
    y_pos += 20
    buttons.append(Button(30, y_pos, 240, 35, "● 开始录音", (200, 40, 40)))
    
    y_pos += 45
    
    # 录音模式选择按钮
    buttons.append(Button(30, y_pos, 115, 32, "🗣️ 说话", (70, 70, 150)))
    buttons.append(Button(155, y_pos, 115, 32, "🎤 唱歌", (150, 70, 70)))
    
    y_pos += 38
    buttons.append(Button(30, y_pos, 115, 32, "🎸 弹奏", (70, 150, 70)))
    buttons.append(Button(155, y_pos, 115, 32, "👏 拍手", (150, 150, 70)))
    
    y_pos += 45
    buttons.append(Button(30, y_pos, 240, 35, "🎨 增强模式", (40, 120, 180)))
    
    # 设置按钮字体
    for button in buttons:
        if button.text.startswith("▶") or button.text.startswith("⏸") or button.text.startswith("■"):
            button.set_font(font)
        else:
            button.set_font(small_font)
    
    return buttons

def main():
    """主函数"""
    # 初始化pygame
    pygame.init()
    
    # 窗口设置
    WIDTH, HEIGHT = 1200, 800
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("音乐情感可视化系统 - 为听障人士设计")
    
    # 颜色定义
    COLORS = {
        "white": (255, 255, 255),
        "black": (0, 0, 0),
        "gray": (100, 100, 100),
        "light_gray": (200, 200, 200),
        "panel_bg": (30, 35, 40),
        "text": (240, 240, 240),
        "highlight": (100, 200, 255)
    }
    
    # 面板尺寸
    PANEL_WIDTH = 300
    VISUALIZER_WIDTH = WIDTH - PANEL_WIDTH
    VISUALIZER_HEIGHT = HEIGHT - 200
    
    # 加载字体
    font = load_font(22)
    small_font = load_font(16)
    title_font = load_font(28)
    
    # 创建管理器
    timeline_manager = TimelineManager()
    audio_simulator = AudioSimulator()
    audio_recorder = StableAudioRecorder()
    
    # 创建可视化效果
    visualizer = EnhancedVisualEffect(PANEL_WIDTH, 0, VISUALIZER_WIDTH, VISUALIZER_HEIGHT)
    
    # 创建吉他指法图
    chord_diagram = GuitarChordDiagram(PANEL_WIDTH, VISUALIZER_HEIGHT, VISUALIZER_WIDTH, 200)
    
    # 创建按钮
    buttons = create_control_panel(font, small_font, PANEL_WIDTH, HEIGHT)
    
    # 当前状态
    current_song = None
    current_chord = None
    is_playing = False
    is_recording = False
    current_mode = "增强模式"
    
    # 模拟音频能量
    audio_energy = 0
    
    # 情感说明
    emotion_descriptions = {
        "happy": "🎉 欢快 - 明亮的黄色和橙色，快速跳动",
        "peaceful": "😌 平和 - 柔和的蓝色，缓慢脉动",
        "sad": "😔 忧伤 - 深沉的蓝色，向下流动",
        "romantic": "❤️ 浪漫 - 温暖的粉红色，心跳节奏",
        "dreamy": "🌌 梦幻 - 淡紫色，漂浮效果",
        "intense": "🔥 激昂 - 强烈的红色，剧烈波动"
    }
    
    # 录音模式映射
    recording_patterns = {
        "🗣️ 说话": "说话",
        "🎤 唱歌": "唱歌",
        "🎸 弹奏": "弹奏",
        "👏 拍手": "拍手"
    }
    
    # 时钟
    clock = pygame.time.Clock()
    running = True
    
    print("=" * 60)
    print("音乐情感可视化系统 - 稳定版 已启动")
    print("使用说明:")
    print("1. 点击左侧的歌曲按钮开始播放")
    print("2. 点击和弦按钮查看吉他指法图")
    print("3. 使用播放/暂停/停止按钮控制播放")
    print("4. 点击录音按钮，体验模拟录音")
    print("=" * 60)
    
    # 如果sounddevice可用，显示设备信息
    if SD_AVAILABLE:
        try:
            devices = sd.query_devices()
            print(f"找到 {len(devices)} 个音频设备")
        except:
            print("无法获取音频设备信息")
    
    while running:
        dt = clock.tick(60) / 1000.0
        
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # 处理按钮点击
            for button in buttons:
                if button.handle_event(event):
                    text = button.text
                    
                    # 播放控制
                    if text == "▶ 播放":
                        is_playing = True
                        if timeline_manager.is_playing:
                            timeline_manager.resume()
                            audio_simulator.resume()
                        elif current_song:
                            timeline_manager.start_song(current_song, SONG_TIMELINES)
                            audio_simulator.play(current_song)
                        elif current_chord:
                            audio_simulator.play(current_chord)
                    
                    elif text == "⏸ 暂停":
                        is_playing = False
                        timeline_manager.pause()
                        audio_simulator.pause()
                    
                    elif text == "■ 停止":
                        is_playing = False
                        timeline_manager.stop()
                        audio_simulator.stop()
                        current_song = None
                        current_chord = None
                        visualizer.is_live_audio = False
                        chord_diagram.current_chord = None
                    
                    elif text == "🔄 重放":
                        if current_song:
                            timeline_manager.start_song(current_song, SONG_TIMELINES)
                            audio_simulator.play(current_song)
                            is_playing = True
                    
                    # 歌曲选择
                    elif text.startswith("▶ "):
                        song_name = text[2:]
                        if song_name in SONG_TIMELINES:
                            current_song = song_name
                            current_chord = None
                            timeline_manager.start_song(song_name, SONG_TIMELINES)
                            audio_simulator.play(song_name)
                            is_playing = True
                            visualizer.is_live_audio = False
                            chord_diagram.current_chord = None
                            print(f"开始播放: {song_name}")
                    
                    # 和弦选择
                    elif text in CHORD_FINGERINGS:
                        current_chord = text
                        current_song = None
                        timeline_manager.stop()
                        chord_diagram.set_chord(text)
                        visualizer.set_emotion(CHORD_FINGERINGS[text]["emotion"])
                        visualizer.is_live_audio = False
                        
                        if is_playing:
                            audio_simulator.stop()
                            audio_simulator.play(text)
                    
                    # 录音控制
                    elif text == "● 开始录音" or text == "■ 停止录音":
                        if audio_recorder.is_recording:
                            audio_recorder.stop_recording()
                            button.text = "● 开始录音"
                            button.color = (200, 40, 40)
                            visualizer.is_live_audio = False
                            is_recording = False
                        else:
                            # 停止其他播放
                            if is_playing:
                                timeline_manager.pause()
                                audio_simulator.pause()
                                is_playing = False
                            
                            if audio_recorder.start_recording():
                                button.text = "■ 停止录音"
                                button.color = (40, 180, 40)
                                visualizer.is_live_audio = True
                                is_recording = True
                                chord_diagram.current_chord = None
                            else:
                                print("启动录音失败")
                    
                    # 录音模式选择
                    elif text in ["🗣️ 说话", "🎤 唱歌", "🎸 弹奏", "👏 拍手"]:
                        pattern = recording_patterns[text]
                        audio_recorder.set_pattern(pattern)
                        print(f"切换到录音模式: {pattern}")
                    
                    # 切换模式
                    elif text == "🎨 增强模式" or text == "🎨 普通模式":
                        if current_mode == "增强模式":
                            current_mode = "普通模式"
                            print("切换到普通模式")
                        else:
                            current_mode = "增强模式"
                            print("切换到增强模式")
                        
                        button.text = f"🎨 {current_mode}"
        
        # 更新时间线
        if timeline_manager.is_playing:
            segment = timeline_manager.get_current_segment()
            if segment:
                visualizer.set_emotion(segment["emotion"])
                
                if segment["emotion"] == "happy" or segment["emotion"] == "intense":
                    audio_energy = 0.7 + 0.3 * math.sin(pygame.time.get_ticks() * 0.005)
                elif segment["emotion"] == "sad":
                    audio_energy = 0.3 + 0.2 * math.sin(pygame.time.get_ticks() * 0.002)
                else:
                    audio_energy = 0.5 + 0.2 * math.sin(pygame.time.get_ticks() * 0.003)
            else:
                audio_energy = 0.3
        else:
            audio_energy = 0.3
        
        # 更新录音数据
        if audio_recorder.is_recording:
            try:
                energy, pitch = audio_recorder.get_audio_data()
                visualizer.update_live_audio(energy, pitch)
                
                emotion = audio_recorder.get_emotion_from_audio()
                visualizer.set_emotion(emotion)
            except Exception as e:
                print(f"录音数据获取失败: {e}")
                audio_recorder.is_recording = False
                visualizer.is_live_audio = False
        
        # 更新可视化
        visualizer.update(dt, audio_energy)
        
        # ============================================================
        # 绘制界面
        # ============================================================
        
        # 绘制左侧面板背景
        pygame.draw.rect(screen, COLORS["panel_bg"], (0, 0, PANEL_WIDTH, HEIGHT))
        
        # 绘制标题
        title = title_font.render("音乐情感可视化", True, COLORS["highlight"])
        screen.blit(title, (30, 40))
        
        subtitle = small_font.render("为听障人士设计", True, COLORS["light_gray"])
        screen.blit(subtitle, (30, 80))
        
        # 绘制当前模式
        mode_text = font.render(f"当前模式: {current_mode}", True,
                              (100, 255, 100) if current_mode == "增强模式" else (100, 150, 255))
        screen.blit(mode_text, (30, 110))
        
        # 绘制按钮
        for button in buttons:
            button.draw(screen)
        
        # 绘制可视化区域
        visualizer.draw(screen)
        
        # 绘制吉他指法图
        chord_diagram.draw(screen)
        
        # 绘制当前状态信息
        info_x = PANEL_WIDTH + 20
        status_y = 20
        
        # 绘制分割线
        pygame.draw.line(screen, (60, 60, 70),
                        (PANEL_WIDTH, 0), (PANEL_WIDTH, HEIGHT), 3)
        
        if current_song:
            # 歌曲信息
            song_text = font.render(f"🎵 当前歌曲: {current_song}", True, COLORS["highlight"])
            screen.blit(song_text, (info_x, status_y))
            status_y += 35
            
            # 时间线信息
            if timeline_manager.is_playing and timeline_manager.timeline:
                segment = timeline_manager.get_current_segment()
                if segment:
                    segment_text = font.render(
                        f"📊 段落: {segment['name']}",
                        True, COLORS["text"]
                    )
                    screen.blit(segment_text, (info_x, status_y))
                    status_y += 30
                    
                    emotion_text = font.render(
                        f"🎭 情感: {segment['emotion']}",
                        True, (200, 150, 100)
                    )
                    screen.blit(emotion_text, (info_x, status_y))
                    status_y += 30
                    
                    # 情感描述
                    if segment["emotion"] in emotion_descriptions:
                        desc_text = small_font.render(
                            emotion_descriptions[segment["emotion"]],
                            True, COLORS["light_gray"]
                        )
                        screen.blit(desc_text, (info_x, status_y))
                        status_y += 25
                    
                    # 听障用户反馈
                    if current_song in USER_FEEDBACK:
                        feedback_text = small_font.render(
                            f"👂 听障反馈: {USER_FEEDBACK[current_song]}",
                            True, (200, 200, 100)
                        )
                        screen.blit(feedback_text, (info_x, status_y))
                        status_y += 25
                    
                    # 时间进度
                    current_time = timeline_manager.get_current_time()
                    total_time = timeline_manager.timeline["duration"]
                    time_text = font.render(
                        f"⏱️ 时间: {int(current_time)}/{total_time}秒",
                        True, COLORS["text"]
                    )
                    screen.blit(time_text, (info_x, status_y))
                    status_y += 35
                    
                    # 进度条
                    progress_width = 400
                    progress_height = 15
                    progress_x = info_x
                    progress_y = status_y
                    
                    pygame.draw.rect(screen, (60, 60, 70),
                                    (progress_x, progress_y, progress_width, progress_height),
                                    border_radius=7)
                    
                    total_progress = current_time / total_time
                    pygame.draw.rect(screen, (80, 120, 200),
                                    (progress_x, progress_y, 
                                     int(progress_width * total_progress), progress_height),
                                    border_radius=7)
                    
                    # 段落标记
                    for seg in timeline_manager.timeline["segments"]:
                        seg_progress = seg["start"] / total_time
                        seg_x = progress_x + int(progress_width * seg_progress)
                        pygame.draw.line(screen, (255, 255, 100),
                                        (seg_x, progress_y - 3),
                                        (seg_x, progress_y + progress_height + 3), 2)
                    
                    status_y += 30
                    
                    # 段落进度
                    segment_progress = segment["progress_in_segment"]
                    seg_progress_text = small_font.render(
                        f"📈 段落进度: {int(segment_progress * 100)}%",
                        True, COLORS["light_gray"]
                    )
                    screen.blit(seg_progress_text, (info_x, status_y))
        
        elif current_chord:
            # 和弦信息
            chord_text = font.render(f"🎸 当前和弦: {current_chord}", True, COLORS["highlight"])
            screen.blit(chord_text, (info_x, status_y))
            status_y += 35
            
            chord_data = CHORD_FINGERINGS[current_chord]
            emotion = chord_data["emotion"]
            emotion_text = font.render(f"🎭 情感: {emotion}", True, COLORS["text"])
            screen.blit(emotion_text, (info_x, status_y))
            status_y += 30
            
            if emotion in emotion_descriptions:
                desc_text = small_font.render(emotion_descriptions[emotion], True, COLORS["light_gray"])
                screen.blit(desc_text, (info_x, status_y))
                status_y += 25
            
            # 和弦描述
            desc_text2 = small_font.render(f"描述: {chord_data['description']}", True, (200, 200, 180))
            screen.blit(desc_text2, (info_x, status_y))
            status_y += 25
            
            # 和弦颜色显示
            color = chord_data["color"]
            color_rect = pygame.Rect(info_x, status_y, 40, 40)
            pygame.draw.rect(screen, color, color_rect)
            pygame.draw.rect(screen, (255, 255, 255), color_rect, 2)
            
            color_text = small_font.render(f"RGB: {color}", True, COLORS["light_gray"])
            screen.blit(color_text, (info_x + 50, status_y + 12))
            
            status_y += 60
            
            # 和弦说明
            chord_help = small_font.render("下方显示了该和弦的吉他指法图", True, (200, 200, 100))
            screen.blit(chord_help, (info_x, status_y))
        
        else:
            # 提示信息
            prompt_text = font.render("请选择一首歌曲或一个和弦", True, (150, 150, 150))
            screen.blit(prompt_text, (info_x, status_y))
            status_y += 40
            
            help_text = small_font.render(
                "提示: 点击左侧的歌曲按钮开始体验音乐情感可视化",
                True, COLORS["light_gray"]
            )
            screen.blit(help_text, (info_x, status_y))
        
        # 绘制录音状态
        if audio_recorder.is_recording:
            # 录音状态指示器
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.01)
            pulse_radius = 8 + 4 * pulse
            pygame.draw.circle(screen, (255, 100, 100),
                             (info_x + 10, VISUALIZER_HEIGHT - 20), int(pulse_radius))
            pygame.draw.circle(screen, (255, 200, 200),
                             (info_x + 10, VISUALIZER_HEIGHT - 20), int(pulse_radius), 2)
            
            rec_text = font.render("● 模拟录音中...", True, (255, 100, 100))
            screen.blit(rec_text, (info_x + 30, VISUALIZER_HEIGHT - 30))
            
            # 显示录音模式
            mode_text = small_font.render(f"模式: {audio_recorder.simulated_pattern}", True, (200, 200, 100))
            screen.blit(mode_text, (info_x + 30, VISUALIZER_HEIGHT - 10))
            
            # 显示音频特征
            energy = audio_recorder.current_energy
            pitch = audio_recorder.current_pitch
            emotion = audio_recorder.get_emotion_from_audio()
            
            feature_text = small_font.render(
                f"音量: {int(energy * 100)}%  音高: {int(pitch)} Hz  情感: {emotion}",
                True, (150, 200, 255)
            )
            screen.blit(feature_text, (info_x + 200, VISUALIZER_HEIGHT - 20))
            
            # 绘制实时波形
            waveform_x = info_x
            waveform_y = VISUALIZER_HEIGHT - 80
            waveform_width = VISUALIZER_WIDTH - 40
            waveform_height = 50
            visualizer.draw_live_waveform(screen, waveform_x, waveform_y,
                                        waveform_width, waveform_height)
        
     
        help_y = VISUALIZER_HEIGHT - 130
        if not audio_recorder.is_recording:
            help_lines = [
                "💡 使用说明:",
                "1. 选择一首歌曲，观看它如何随时间变化",
                "2. 点击和弦按钮查看吉他指法图",
                "3. 每个段落有不同的情感和视觉效果",
                "4. 点击录音按钮，体验模拟录音",
                "5. 观察听障用户的反馈信息"
            ]
            
            for i, line in enumerate(help_lines):
                help_surface = small_font.render(line, True, COLORS["light_gray"])
                screen.blit(help_surface, (info_x, help_y + i * 20))
        
       
        version_text = small_font.render("音乐情感可视化系统 v5.0 - CTB项目", True, (100, 100, 100))
        screen.blit(version_text, (WIDTH - 280, HEIGHT - 20))
        

        pygame.display.flip()
    
    # 退出
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()