"""
This file contains all the constants used in the program.
"""

TWITTER_TEXTAREA_CLASS = "public-DraftStyleDefault-block public-DraftStyleDefault-ltr"
TWITTER_POST_BUTTON_XPATH = "/html/body/div[1]/div/div/div[2]/main/div/div/div/div[1]/div/div[3]/div/div[2]/div[1]/div/div/div/div[2]/div[2]/div[2]/div/div/div/div[3]"

OPTIONS = [
    "YouTube Shorts Automation",
    "Twitter Bot",
    "Affiliate Marketing",
    "Outreach",
    "Douyin Short Video Automation",
    "Quit"
]

TWITTER_OPTIONS = [
    "Post something",
    "Show all Posts",
    "Setup CRON Job",
    "Quit"
]

TWITTER_CRON_OPTIONS = [
    "Once a day",
    "Twice a day",
    "Thrice a day",
    "Quit"
]

YOUTUBE_OPTIONS = [
    "Upload Short",
    "Show all Shorts",
    "Setup CRON Job",
    "Quit"
]

YOUTUBE_CRON_OPTIONS = [
    "Once a day",
    "Twice a day",
    "Thrice a day",
    "Quit"
]

# YouTube Section
YOUTUBE_TEXTBOX_ID = "textbox"
YOUTUBE_MADE_FOR_KIDS_NAME = "VIDEO_MADE_FOR_KIDS_MFK"
YOUTUBE_NOT_MADE_FOR_KIDS_NAME = "VIDEO_MADE_FOR_KIDS_NOT_MFK"
YOUTUBE_NEXT_BUTTON_ID = "next-button"
YOUTUBE_RADIO_BUTTON_XPATH = "//*[@id=\"radioLabel\"]"
YOUTUBE_DONE_BUTTON_ID = "done-button"

# Amazon Section (AFM)$
AMAZON_PRODUCT_TITLE_ID = "productTitle"
AMAZON_FEATURE_BULLETS_ID = "feature-bullets"

# Douyin Section (抖音平台常量)
DOUYIN_BASE_URL = "https://www.douyin.com"
DOUYIN_UPLOAD_URL = "https://creator.douyin.com/creator-micro/content"
DOUYIN_UPLOAD_SELECTOR = "input[type='file']"
DOUYIN_UPLOAD_XPATH = "//input[@type='file']"
DOUYIN_TITLE_SELECTOR = "textarea[name='title']"
DOUYIN_DESC_SELECTOR = "textarea[name='description']"
DOUYIN_PUBLISH_SELECTOR = "button.publish-button"
DOUYIN_VIDEO_LINK_SELECTOR = "a.video-link"
DOUYIN_JS_UPLOAD_TRIGGER = "document.querySelector('input[type=file]').click();"
DOUYIN_UPLOAD_WAIT_TIME = 10  # seconds to wait for upload

DOUYIN_OPTIONS = [
    "上传短视频",
    "查看所有视频",
    "设置定时任务",
    "返回"
]

DOUYIN_CRON_OPTIONS = [
    "每天一次",
    "每天两次",
    "每天三次",
    "返回"
]
