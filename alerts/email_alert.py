import smtplib
from email.mime.text import MIMEText

class EmailAlert:
    def __init__(self, cfg):
        self.address = cfg.get('address')
        self.app_password = cfg.get('app_password')
        self.smtp_server = cfg.get('smtp_server','smtp.gmail.com')
        self.smtp_port = cfg.get('smtp_port',587)

    def send(self, subject, body):
        msg = MIMEText(body, 'plain', 'utf-8')
        msg['Subject'] = subject
        msg['From'] = self.address
        msg['To'] = self.address
        server = smtplib.SMTP(self.smtp_server, int(self.smtp_port))
        server.ehlo()
        server.starttls()
        server.login(self.address, self.app_password)
        server.sendmail(self.address, [self.address], msg.as_string())
        server.quit()
