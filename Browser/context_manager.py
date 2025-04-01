import logging, uuid
import os
from dataclasses import dataclass, field
from typing import Optional, Pattern
from pathlib import Path
from playwright.sync_api import sync_playwright, BrowserContext as PlaywrightBrowserContext, ViewportSize
from Browser.page_manager import PageManager
from Utils.config_loader import ConfigLoader

# 设置日志记录器
logger = logging.getLogger(__name__)

@dataclass
class BrowserContextConfig:
    """
    浏览器上下文配置类，定义了浏览器上下文（例如页面加载、网络请求、下载等）的相关参数。
    """
    minimum_wait_page_load_time: float = 0.25  # 页面加载的最小等待时间
    maximum_wait_page_load_time: float = 10.0  # 页面加载的最大等待时间
    wait_for_network_idle_page_load_time: float = 5.0  # 网络空闲时等待的时间（用于判断页面加载完毕）
    wait_between_actions: float = 0.5  # 执行操作之间的等待时间
    no_viewport: Optional[bool] = True  # 是否禁用视口，默认启用
    viewport: ViewportSize | None = None  # 浏览器窗口的大小设置，默认为 None
    accept_downloads: bool = True  # 是否接受下载
    save_downloads_path: Optional[str] = None  # 下载文件保存路径
    record_video_dir: Optional[Path] = None  # 视频录制存储目录
    record_video_size: ViewportSize | None = None  # 视频录制的分辨率
    record_har_url_filter: Optional[Pattern[str]] = None  # HAR记录的URL过滤器
    trace_path: Optional[str] = None  # 记录浏览器操作的痕迹

class ContextManager:
    def __init__(self, playwright_browser, config: BrowserContextConfig = BrowserContextConfig()):
        """浏览器上下文管理类
        负责创建浏览器上下文并管理上下文中的页面。
        """
        try:
            self.trace = ConfigLoader.TRACE
            # 创建唯一的上下文 ID 用于标识此浏览器上下文
            self.context_id = str(uuid.uuid4())
            logger.debug(f'浏览器上下文: {self.context_id}')
            
            # 保持传入的浏览器实例
            self.playwright_browser = playwright_browser
            
            # 创建 Playwright 浏览器上下文
            self.playwright_context: PlaywrightBrowserContext = self.playwright_browser.new_context(
                no_viewport=config.no_viewport,
                viewport=config.viewport,
                accept_downloads=config.accept_downloads,
                record_video_dir=str(config.record_video_dir) if config.record_video_dir else None,
                record_video_size=config.record_video_size,
                record_har_path=os.path.join(config.trace_path, f'{self.context_id}.har') if config.trace_path else None,
                record_har_url_filter=config.record_har_url_filter
            )

        except Exception as e:
            logger.error(f"创建浏览器上下文失败: {str(e)}")
            raise RuntimeError("创建浏览器上下文失败.") from e

    def new_page(self):
        """创建新页面并返回 PageManager 实例
        该方法返回一个 PageManager 实例，便于在当前上下文中操作页面。
        """
        try:
            return PageManager(self.playwright_context)
        except Exception as e:
            logger.error(f"创建新页面失败: {str(e)}")
            raise RuntimeError(f"创建新页面失败.") from e

    def close(self):
        """关闭浏览器上下文
        在使用完浏览器上下文后，需要调用该方法以释放资源。
        """
        try:
            if self.playwright_context:
                self.playwright_context.close()
                # logger.info(f"Browser context {self.context_id} closed successfully.")
        except Exception as e:
            logger.error(f"关闭浏览器上下文失败 {self.context_id}: {str(e)}")
            raise RuntimeError(f"关闭浏览器上下文失败 {self.context_id}.") from e
        
    def start_recording(self):
        """开启页面操作录制
        """
        if self.trace:
            try:

                self.playwright_context.tracing.start(
                    screenshots=True,
                    snapshots=True,
                    sources=True
                )
                # logger.info(f"开始录制: {trace_file}")
            except Exception as e:
                # logger.error(f"开启录制失败: {str(e)}")
                raise RuntimeError(f"开启录制失败: {str(e)}") from e

    # def stop_recording(self):
    #     """
    #     停止页面操作录制并保存文件
    #     """
    #     try:
    #         self.playwright_context.tracing.stop()
    #     except Exception as e:
    #         # logger.error(f"停止录制失败: {str(e)}")
    #         raise RuntimeError(f"停止录制失败: {str(e)}") from e
        
    
    def start_chunk_recording(self):
        """开始一个新的录制段"""
        if self.trace:
            try:
                self.playwright_context.tracing.start_chunk()
            except Exception as e:
                # logger.error(f"开启 chunk 录制失败: {str(e)}")
                raise RuntimeError(f"开启 chunk 录制失败: {str(e)}") from e
        
    
    def stop_chunk_recording(self, trace_dir: str, trace_name: str = "trace"):
        """停止当前录制段并保存"""
        if self.trace:
            try:
                if not trace_dir:
                    raise ValueError("trace_dir 不能为空")
                os.makedirs(trace_dir, exist_ok=True)
                trace_file = os.path.join(trace_dir, f"{trace_name}.zip")
                self.playwright_context.tracing.stop_chunk(path=trace_file)
                # logger.info(f"录制 chunk 完成: {trace_file}")
            except Exception as e:
                # logger.error(f"停止 chunk 录制失败: {str(e)}")
                raise RuntimeError(f"停止 chunk 录制失败: {str(e)}") from e