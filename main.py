import os,json,random,datetime,subprocess,textwrap
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

ROOT=Path(__file__).parent
CFG=json.loads((ROOT/'config.json').read_text())
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
# This starter deliberately creates original educational slides rather than copying videos.
LESSONS={
 'どうぶつ':[('いぬ','わんわん'),('ねこ','にゃー'),('うし','もー')],
 'のりもの':[('くるま','ぶーぶー'),('でんしゃ','がたんごとん'),('ふね','ぷかぷか')],
 'ひらがな':[('あ','あひる'),('い','いぬ'),('う','うさぎ')],
 'かず':[('1','ひとつ'),('2','ふたつ'),('3','みっつ')],
 'いろ':[('あか','りんご'),('あお','そら'),('きいろ','バナナ')],
 '童話':[('はじまり','ちいさな冒険'),('ともだち','いっしょに進もう'),('おしまい','またあした')],
 '宇宙':[('たいよう','ひかる星'),('つき','夜の空'),('ちきゅう','わたしたちの星')],
 '恐竜':[('ティラノサウルス','大きな歯'),('トリケラトプス','三本の角'),('ブラキオサウルス','長い首')]
}
def font(size):
 for p in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',FONT]:
  if Path(p).exists():return ImageFont.truetype(p,size)
 return ImageFont.load_default()
def make_video(topic,index):
 out=ROOT/'output';out.mkdir(exist_ok=True)
 frames=out/f'frames_{index}';frames.mkdir(exist_ok=True)
 palette=['#FBE7C6','#B4F8C8','#A0E7E5','#FFAEBC']
 entries=[(f'{topic}をおぼえよう','いっしょに たのしく まなぼう')]+LESSONS[topic]+[('できたね！','また あそぼう')]
 for i,(big,small) in enumerate(entries):
  im=Image.new('RGB',(1080,1920),palette[i%4]);d=ImageDraw.Draw(im)
  d.rounded_rectangle((70,460,1010,1400),radius=75,fill='white')
  d.text((540,790),big,font=font(110 if len(big)<10 else 75),fill='#243047',anchor='mm')
  d.text((540,1060),small,font=font(58),fill='#52627A',anchor='mm')
  d.text((540,1700),'オリジナル こども知育',font=font(46),fill='#243047',anchor='mm')
  im.save(frames/f'{i:02d}.png')
 concat=frames/'list.txt';concat.write_text(''.join(f"file '{(frames/f'{i:02d}.png').resolve()}'\nduration 9\n" for i in range(len(entries)))+f"file '{(frames/f'{len(entries)-1:02d}.png').resolve()}'\n")
 video=out/f'{datetime.date.today()}_{index}_{topic}.mp4'
 subprocess.run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(concat),'-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-t',str(len(entries)*9),'-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','veryfast','-c:a','aac','-shortest',str(video)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 return video

def upload(video,topic):
 raw=os.environ.get('YOUTUBE_TOKEN_JSON')
 if not raw:print('No OAuth token: video generated locally, upload skipped:',video);return
 creds=Credentials.from_authorized_user_info(json.loads(raw),['https://www.googleapis.com/auth/youtube.upload'])
 if creds.expired and creds.refresh_token:creds.refresh(Request())
 yt=build('youtube','v3',credentials=creds)
 body={'snippet':{'title':f'{topic}をおぼえよう！ | こども知育ショート','description':'オリジナルの子ども向け知育動画です。','categoryId':'27','defaultLanguage':'ja'},'status':{'privacyStatus':os.environ.get('VIDEO_PRIVACY') or CFG['privacy'],'selfDeclaredMadeForKids':True,'containsSyntheticMedia':False}}
 result=yt.videos().insert(part='snippet,status',body=body,media_body=MediaFileUpload(str(video),mimetype='video/mp4',resumable=True)).execute()
 print('Uploaded:',result['id'])

def main():
 # Deterministic daily rotation; replace with licensed trend/metadata analysis later.
 rng=random.Random(datetime.date.today().isoformat());count=max(1,min(3,int(os.environ.get('VIDEO_COUNT') or CFG['daily_videos'])));chosen=os.environ.get('VIDEO_TOPIC','auto');topics=([chosen]*count if chosen in LESSONS else rng.sample(CFG['topics'],count))
 for i,topic in enumerate(topics,1):upload(make_video(topic,i),topic)
if __name__=='__main__':main()
