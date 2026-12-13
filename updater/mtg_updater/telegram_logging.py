"""
A logging handler that posts each message to a Telegram chat as it happens, so a long run can be followed from a phone.
Enabled in settings.py when TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are set.
A message logged with extra={'telegram': False} stays out of the chat (routine lines that only prove a cron job ran).
"""
import json
import logging
import sys
import urllib.error
import urllib.request

MAX_MESSAGE_LENGTH = 4096  # Telegram's limit


class TelegramHandler(logging.Handler):
    def __init__(self, token: str, chat_id: str, prefix: str = '', timeout: float = 10, level=logging.NOTSET):
        super().__init__(level)
        self.url = f'https://api.telegram.org/bot{token}/sendMessage'
        self.chat_id = chat_id
        self.prefix = prefix
        self.timeout = timeout

    def emit(self, record: logging.LogRecord) -> None:
        if getattr(record, 'telegram', True) is False:
            return  # logger.info(..., extra={'telegram': False}): for the console and cron.log only
        level = f'{record.levelname}: ' if record.levelno >= logging.WARNING else ''
        text = f'{self.prefix}{level}{self.format(record)}'[:MAX_MESSAGE_LENGTH]
        body = json.dumps({'chat_id': self.chat_id, 'text': text, 'disable_web_page_preview': True}).encode()
        request = urllib.request.Request(self.url, data=body, headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout):
                pass
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            # A chat that can't be reached must never stop an import; the message still went to the console.
            # The URL holds the bot token, so it's never printed.
            print(f'Telegram logging failed: {getattr(e, "code", "")} {getattr(e, "reason", e)}', file=sys.stderr)
