package com.aifinance.sim;
import android.content.*;
import android.app.*;
import androidx.work.*;
import org.json.*;
import java.net.*;
import java.io.*;
import java.util.concurrent.TimeUnit;
public final class ReportWorker extends Worker {
 public ReportWorker(Context context,WorkerParameters params){super(context,params);}
 public static void schedule(Context c){WorkManager.getInstance(c).enqueueUniquePeriodicWork("finance-report",ExistingPeriodicWorkPolicy.KEEP,new PeriodicWorkRequest.Builder(ReportWorker.class,30,TimeUnit.MINUTES).setConstraints(new Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()).build());}
 public Result doWork(){Context c=getApplicationContext();if(!c.getSharedPreferences("alerts",0).getBoolean("background_enabled",false))return Result.success();
 try{HttpURLConnection conn=(HttpURLConnection)new URL("https://raw.githubusercontent.com/filomilo001/AI-FINANCE/main/state/report.json").openConnection();conn.setConnectTimeout(15000);conn.setReadTimeout(15000);conn.setInstanceFollowRedirects(false);JSONObject report;try{if(conn.getResponseCode()!=200)return Result.retry();ByteArrayOutputStream out=new ByteArrayOutputStream();try(InputStream in=conn.getInputStream()){byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){out.write(b,0,n);if(out.size()>2000000)return Result.failure();}}report=new JSONObject(out.toString("UTF-8"));}finally{conn.disconnect();}
 if(!"simulation".equals(report.optString("mode"))||report.optBoolean("real_trading",true))return Result.failure();
 if(android.os.Build.VERSION.SDK_INT>=33&&c.checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=android.content.pm.PackageManager.PERMISSION_GRANTED)return Result.success();
 NotificationManager nm=(NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE);if(nm==null||!nm.areNotificationsEnabled())return Result.success();
 JSONObject coord=report.optJSONObject("coordination");JSONArray alerts=coord==null?null:coord.optJSONArray("alerts");java.util.TreeSet<String> risks=new java.util.TreeSet<>();if(alerts!=null)for(int i=0;i<alerts.length();i++)risks.add(alerts.optString(i));
 publish(c,nm,"risk",1,"Risque simulation",android.text.TextUtils.join("\n",risks));publish(c,nm,"data",2,"Données financières",report.isNull("market_error")?"":"Données de marché indisponibles. Vérifier le rapport.");
 JSONObject team=report.optJSONObject("ai_team");JSONArray agents=team==null?null:team.optJSONArray("agents");boolean error=false;if(agents!=null)for(int i=0;i<agents.length();i++){JSONObject a=agents.optJSONObject(i);if(a!=null&&"error".equals(a.optString("status")))error=true;}publish(c,nm,"agents",3,"Équipe IA",error?"Une erreur figure dans la dernière analyse disponible.":"");publish(c,nm,"economy",4,"Calendrier économique",economicMessage(c,report));return Result.success();
 }catch(Exception e){return Result.retry();}}
 static String economicMessage(Context context,JSONObject report){
 if(!context.getSharedPreferences("alerts",0).getBoolean("economic_enabled",true))return "";
 JSONArray events=report.optJSONArray("event_alerts");java.util.TreeSet<String> lines=new java.util.TreeSet<>();
 if(events!=null)for(int i=0;i<events.length();i++){JSONObject e=events.optJSONObject(i);if(e==null)continue;try{java.text.SimpleDateFormat fmt=new java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX",java.util.Locale.US);fmt.setLenient(false);java.util.Date date=fmt.parse(e.optString("scheduled_at"));if(date==null)continue;long delta=date.getTime()-System.currentTimeMillis();if(delta<=0||delta>86400000L)continue;lines.add(e.optString("title")+" • "+e.optString("source")+" • "+e.optString("scheduled_at"));}catch(Exception ignored){}}
 return android.text.TextUtils.join("\n",lines);
 }
 static void publish(Context c,NotificationManager nm,String channel,int id,String title,String message){SharedPreferences p=c.getSharedPreferences("alerts",0);if(message.isEmpty()){p.edit().remove(channel).apply();nm.cancel(id);return;}if(message.equals(p.getString(channel,"")))return;if(android.os.Build.VERSION.SDK_INT>=26)nm.createNotificationChannel(new NotificationChannel(channel,title,NotificationManager.IMPORTANCE_DEFAULT));PendingIntent open=PendingIntent.getActivity(c,id,new Intent(c,MainActivity.class),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);Notification.Builder b=android.os.Build.VERSION.SDK_INT>=26?new Notification.Builder(c,channel):new Notification.Builder(c);nm.notify(id,b.setSmallIcon(android.R.drawable.stat_notify_error).setContentTitle("AI Finance • "+title).setContentText(message).setStyle(new Notification.BigTextStyle().bigText(message)).setVisibility(Notification.VISIBILITY_PRIVATE).setContentIntent(open).setAutoCancel(true).build());p.edit().putString(channel,message).apply();}
}
