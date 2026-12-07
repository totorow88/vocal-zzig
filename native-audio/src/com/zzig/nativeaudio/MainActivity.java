package com.zzig.nativeaudio;
import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.*;
import android.provider.OpenableColumns;
import android.view.View;
import android.widget.*;
import java.io.*;
import java.util.Locale;

public class MainActivity extends Activity {
 private TextView status; private EditText url, start, end; private final Handler ui=new Handler(Looper.getMainLooper());
 private final Runnable poll=new Runnable(){public void run(){if(status!=null)status.setText(AudioService.snapshot);ui.postDelayed(this,500);}};
 private void send(String action){Intent i=new Intent(this,AudioService.class).setAction(action);if("play".equals(action))startForegroundService(i);else startService(i);}
 private void load(Uri uri,String name){Intent i=new Intent(this,AudioService.class).setAction("load").setData(uri).putExtra("title",name);startForegroundService(i);}
 private Button button(LinearLayout box,String name,Runnable r){Button b=new Button(this);b.setText(name);b.setAllCaps(false);box.addView(b);b.setOnClickListener(v->{try{r.run();}catch(Exception e){Toast.makeText(this,e.getMessage(),Toast.LENGTH_LONG).show();}});return b;}
 private TextView text(LinearLayout box,String value,int size){TextView t=new TextView(this);t.setText(value);t.setTextSize(size);t.setPadding(0,8,0,8);box.addView(t);return t;}
 @Override public void onCreate(Bundle state){super.onCreate(state);ScrollView scroll=new ScrollView(this);LinearLayout box=new LinearLayout(this);box.setOrientation(1);box.setPadding(24,24,24,32);scroll.addView(box);setContentView(scroll);
  text(box,"찍찍이 · 화면 꺼짐 재생",24);
  text(box,"브라우저 없이 휴대폰에서 직접 재생합니다. 사용 권한이 있는 음원만 선택하거나 직접 다운로드하세요.",15);
  button(box,"음원 파일 선택",()->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("audio/*");i.addCategory(Intent.CATEGORY_OPENABLE);i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);startActivityForResult(i,11);});
  button(box,"테스트 음원 재생",()->{try{File f=new File(getCacheDir(),"test-tone.wav");if(!f.exists())makeTone(f);load(Uri.fromFile(f),"테스트 음원 60초");}catch(IOException e){throw new RuntimeException(e);}});
  status=text(box,"음원 대기",16);
  button(box,"재생 / 이어서 듣기",()->send("play"));button(box,"일시정지",()->send("pause"));button(box,"정지 · 반복 해제",()->send("stop"));
  text(box,"구간 반복 (초 단위)",16);LinearLayout row=new LinearLayout(this);row.setOrientation(0);box.addView(row);start=new EditText(this);start.setHint("시작");start.setInputType(8194);start.setText("0");row.addView(start,new LinearLayout.LayoutParams(0,-2,1));end=new EditText(this);end.setHint("종료");end.setInputType(8194);end.setText("10");row.addView(end,new LinearLayout.LayoutParams(0,-2,1));
  button(box,"A-B 반복 적용",()->{long a=Math.round(Double.parseDouble(start.getText().toString())*1000),b=Math.round(Double.parseDouble(end.getText().toString())*1000);if(a<0||b-a<300)throw new IllegalArgumentException("종료는 시작보다 0.3초 이상 뒤여야 합니다");Intent i=new Intent(this,AudioService.class).setAction("loop").putExtra("a",a).putExtra("b",b);startService(i);});
  button(box,"반복 해제",()->send("unloop"));
  text(box,"직접 음원 다운로드",18);text(box,"MP3/M4A/WAV 등 실제 HTTPS 음원 파일 주소만 지원합니다. 유튜브 영상 페이지는 음원 파일 주소가 아닙니다.",14);
  url=new EditText(this);url.setSingleLine(true);url.setInputType(17);url.setHint("https://.../music.mp3");box.addView(url);
  button(box,"휴대폰 Download 폴더에 저장",()->download());
  if(Build.VERSION.SDK_INT>=33&&checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED)requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},21);
 }
 private void download(){Uri u=Uri.parse(url.getText().toString().trim());String host=u.getHost(),path=u.getPath();if(!"https".equalsIgnoreCase(u.getScheme())||host==null||path==null||!path.toLowerCase(Locale.ROOT).matches(".*\\.(mp3|m4a|aac|wav|ogg|flac|opus|webm)$"))throw new IllegalArgumentException("직접 HTTPS 음원 파일 주소를 입력하세요");
  String ext=path.substring(path.lastIndexOf('.')).toLowerCase(Locale.ROOT);String name="zzig-"+System.currentTimeMillis()+ext;
  DownloadManager.Request r=new DownloadManager.Request(u).setTitle("찍찍이 음원 저장").setDescription(name).setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED).setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS,name);
  long id=((DownloadManager)getSystemService(DOWNLOAD_SERVICE)).enqueue(r);Toast.makeText(this,"다운로드 요청 "+id+" · 완료 후 음원 파일 선택",Toast.LENGTH_LONG).show();}
 @Override protected void onActivityResult(int req,int result,Intent d){super.onActivityResult(req,result,d);if(req!=11||result!=RESULT_OK||d==null||d.getData()==null)return;Uri u=d.getData();try{getContentResolver().takePersistableUriPermission(u,Intent.FLAG_GRANT_READ_URI_PERMISSION);}catch(Exception ignored){}String name="내 음원";try(Cursor c=getContentResolver().query(u,new String[]{OpenableColumns.DISPLAY_NAME},null,null,null)){if(c!=null&&c.moveToFirst())name=c.getString(0);}catch(Exception ignored){}load(u,name);}
 @Override protected void onResume(){super.onResume();ui.removeCallbacks(poll);ui.post(poll);}
 @Override protected void onPause(){ui.removeCallbacks(poll);super.onPause();}
 private static void le(DataOutputStream o,int v,int n)throws IOException{for(int i=0;i<n;i++)o.write((v>>>(i*8))&255);}
 private static void makeTone(File f)throws IOException{int rate=8000,n=rate*60;try(DataOutputStream o=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(f)))){o.writeBytes("RIFF");le(o,36+n*2,4);o.writeBytes("WAVEfmt ");le(o,16,4);le(o,1,2);le(o,1,2);le(o,rate,4);le(o,rate*2,4);le(o,2,2);le(o,16,2);o.writeBytes("data");le(o,n*2,4);for(int i=0;i<n;i++)le(o,(int)(Math.sin(i*Math.PI*2*440/rate)*3500),2);}}
}