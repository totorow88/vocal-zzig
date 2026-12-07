package com.zzig.nativeaudio;
import android.app.*;
import android.content.*;
import android.media.*;
import android.media.session.*;
import android.net.Uri;
import android.os.*;

public class AudioService extends Service {
 public static volatile String snapshot="음원 대기";
 private final Handler h=new Handler(Looper.getMainLooper());
 private MediaPlayer player; private MediaSession session; private AudioManager manager; private AudioFocusRequest focus; private boolean ready=false,requested=false,loop=false,foreground=false;
 private long a=0,b=0;private String title="찍찍이";private int state=PlaybackState.STATE_NONE;private final String CHANNEL="zzig_audio";
 private final AudioAttributes attrs=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build();
 private final Runnable ticker=new Runnable(){public void run(){if(ready&&player!=null){try{if(player.isPlaying()&&loop&&player.getCurrentPosition()>=b)player.seekTo((int)a);update();}catch(Exception e){fail(e.getMessage());}}h.postDelayed(this,250);}};
 private final BroadcastReceiver noisy=new BroadcastReceiver(){public void onReceive(Context c,Intent i){pause();}};
 @Override public void onCreate(){super.onCreate();manager=(AudioManager)getSystemService(AUDIO_SERVICE);NotificationManager nm=getSystemService(NotificationManager.class);nm.createNotificationChannel(new NotificationChannel(CHANNEL,"찍찍이 재생",NotificationManager.IMPORTANCE_LOW));
  session=new MediaSession(this,"ZzigNativeAudio");session.setFlags(MediaSession.FLAG_HANDLES_MEDIA_BUTTONS|MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS);
  session.setCallback(new MediaSession.Callback(){@Override public void onPlay(){play();}@Override public void onPause(){pause();}@Override public void onStop(){stopPlayback();}@Override public void onSeekTo(long pos){if(ready&&player!=null)try{player.seekTo((int)Math.max(0,Math.min(pos,player.getDuration())));update();}catch(Exception ignored){} }});
  session.setActive(true);focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(attrs).setOnAudioFocusChangeListener(x->{if(x==AudioManager.AUDIOFOCUS_LOSS||x==AudioManager.AUDIOFOCUS_LOSS_TRANSIENT||x==AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK)pause();},h).build();
  if(Build.VERSION.SDK_INT>=33)registerReceiver(noisy,new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),Context.RECEIVER_NOT_EXPORTED);else registerReceiver(noisy,new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY));
  h.post(ticker);
 }
 private PendingIntent action(String a,int n){return PendingIntent.getService(this,n,new Intent(this,AudioService.class).setAction(a),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);}
 private Notification notification(){boolean playing=state==PlaybackState.STATE_PLAYING;PendingIntent app=PendingIntent.getActivity(this,0,new Intent(this,MainActivity.class),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  return new Notification.Builder(this,CHANNEL).setSmallIcon(android.R.drawable.ic_media_play).setContentTitle(title).setContentText(loop?"구간 반복":"찍찍이 · 화면 꺼짐 재생").setContentIntent(app).setVisibility(Notification.VISIBILITY_PUBLIC).setOnlyAlertOnce(true).setOngoing(playing).addAction(new Notification.Action.Builder(playing?android.R.drawable.ic_media_pause:android.R.drawable.ic_media_play,playing?"일시정지":"재생",action(playing?"pause":"play",1)).build()).addAction(new Notification.Action.Builder(android.R.drawable.ic_menu_close_clear_cancel,"정지",action("stop",2)).build()).setStyle(new Notification.MediaStyle().setMediaSession(session.getSessionToken()).setShowActionsInCompactView(0,1)).build();
 }
 private void foreground(){startForeground(42,notification());foreground=true;}
 private void notifyState(){if(foreground)getSystemService(NotificationManager.class).notify(42,notification());}
 private void setState(int s){state=s;update();notifyState();}
 private void update(){long pos=0,dur=0;try{if(ready&&player!=null){pos=player.getCurrentPosition();dur=player.getDuration();}}catch(Exception ignored){}
  session.setPlaybackState(new PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY|PlaybackState.ACTION_PAUSE|PlaybackState.ACTION_PLAY_PAUSE|PlaybackState.ACTION_STOP|PlaybackState.ACTION_SEEK_TO).setState(state,pos,state==PlaybackState.STATE_PLAYING?1f:0f,SystemClock.elapsedRealtime()).build());
  snapshot=title+" · "+String.format(java.util.Locale.ROOT,"%.1f / %.1f초",pos/1000.0,dur/1000.0)+(state==PlaybackState.STATE_PLAYING?" · 재생 중":state==PlaybackState.STATE_BUFFERING?" · 준비 중":" · 정지/일시정지")+(loop?" · A-B 반복":"");
 }
 private void clear(){ready=false;requested=false;loop=false;if(player!=null){try{player.release();}catch(Exception ignored){}player=null;}manager.abandonAudioFocusRequest(focus);}
 private void load(Uri uri,String name){clear();title=name==null?"내 음원":name;session.setMetadata(new MediaMetadata.Builder().putString(MediaMetadata.METADATA_KEY_TITLE,title).putString(MediaMetadata.METADATA_KEY_ARTIST,"찍찍이").build());setState(PlaybackState.STATE_BUFFERING);foreground();requested=true;
  try{MediaPlayer p=new MediaPlayer();player=p;p.setAudioAttributes(attrs);p.setWakeMode(this,PowerManager.PARTIAL_WAKE_LOCK);p.setDataSource(this,uri);p.setOnPreparedListener(x->{if(player!=x)return;ready=true;session.setMetadata(new MediaMetadata.Builder().putString(MediaMetadata.METADATA_KEY_TITLE,title).putString(MediaMetadata.METADATA_KEY_ARTIST,"찍찍이").putLong(MediaMetadata.METADATA_KEY_DURATION,x.getDuration()).build());if(requested)play();else setState(PlaybackState.STATE_PAUSED);});p.setOnCompletionListener(x->{if(player==x){if(loop){x.seekTo((int)a);play();}else{requested=false;manager.abandonAudioFocusRequest(focus);setState(PlaybackState.STATE_PAUSED);}}});p.setOnErrorListener((x,what,extra)->{if(player==x)fail("오디오 오류 "+what+"/"+extra);return true;});p.prepareAsync();}catch(Exception e){fail(e.getMessage());}
 }
 private void play(){requested=true;if(!ready||player==null){if(state!=PlaybackState.STATE_BUFFERING){snapshot="음원 파일을 먼저 선택하세요.";stopSelf();}return;}try{if(!foreground)foreground();if(manager.requestAudioFocus(focus)!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED){requested=false;setState(PlaybackState.STATE_PAUSED);snapshot="오디오 포커스를 얻지 못했습니다.";return;}if(loop&&(player.getCurrentPosition()<a||player.getCurrentPosition()>=b))player.seekTo((int)a);player.start();setState(PlaybackState.STATE_PLAYING);}catch(Exception e){fail(e.getMessage());}}
 private void pause(){requested=false;if(ready&&player!=null)try{if(player.isPlaying())player.pause();}catch(Exception ignored){}manager.abandonAudioFocusRequest(focus);setState(PlaybackState.STATE_PAUSED);}
 private void stopPlayback(){loop=false;pause();}
 private void fail(String reason){clear();setState(PlaybackState.STATE_ERROR);snapshot="재생 실패: "+reason;stopForeground(STOP_FOREGROUND_REMOVE);foreground=false;stopSelf();}
 @Override public int onStartCommand(Intent i,int flags,int id){if(i==null)return START_NOT_STICKY;String x=i.getAction();if("load".equals(x)&&i.getData()!=null){load(i.getData(),i.getStringExtra("title"));}else if("play".equals(x)){if(!foreground)foreground();play();}else if("pause".equals(x))pause();else if("stop".equals(x))stopPlayback();else if("unloop".equals(x)){loop=false;update();notifyState();}else if("loop".equals(x)){long s=i.getLongExtra("a",0),e=i.getLongExtra("b",0);if(ready&&player!=null&&s>=0&&e-s>=300&&e<=player.getDuration()){a=s;b=e;loop=true;player.seekTo((int)a);play();}else snapshot="음원 길이 안에서 반복 범위를 지정하세요.";}return START_NOT_STICKY;}
 @Override public IBinder onBind(Intent i){return null;}
 @Override public void onDestroy(){h.removeCallbacksAndMessages(null);try{unregisterReceiver(noisy);}catch(Exception ignored){}clear();session.release();stopForeground(STOP_FOREGROUND_REMOVE);super.onDestroy();}
}