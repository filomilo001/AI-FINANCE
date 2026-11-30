package com.aifinance.sim;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
import org.json.*;
import java.net.*;
import java.io.*;
import java.util.Locale;
public class MainActivity extends Activity {
 TextView status; Button refresh; LinearLayout charts; final android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper()); final Runnable tick=new Runnable(){public void run(){if(refresh.isEnabled())load();handler.postDelayed(this,60000);}};
 public void onCreate(Bundle b){super.onCreate(b);
 ScrollView scroll=new ScrollView(this); LinearLayout l=new LinearLayout(this);l.setOrientation(1);l.setPadding(32,64,32,32);l.setBackgroundColor(0xfff1f5f9);scroll.addView(l);setContentView(scroll);
 TextView h=new TextView(this);h.setText("AI FINANCE — Simulation autonome");h.setTextSize(26);h.setTextColor(0xff123b46);h.setTypeface(null,android.graphics.Typeface.BOLD);l.addView(h);
 Button notifications=new Button(this);notifications.setText("Activer les alertes locales");l.addView(notifications);notifications.setOnClickListener(v->{if(android.os.Build.VERSION.SDK_INT>=33)requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},10);else Toast.makeText(this,"Alertes disponibles lorsque le tableau est actualisé",Toast.LENGTH_LONG).show();});
 refresh=new Button(this);refresh.setText("Actualiser le rapport");l.addView(refresh);refresh.setOnClickListener(v->load());
 charts=new LinearLayout(this);charts.setOrientation(1);l.addView(charts);status=new TextView(this);status.setTextSize(17);status.setTextColor(0xff183340);status.setBackgroundColor(0xffffffff);status.setPadding(20,20,20,20);l.addView(status);
 Button real=new Button(this);real.setText("Mode réel — verrouillé");real.setEnabled(false);l.addView(real);load();}
 protected void onStart(){super.onStart();handler.postDelayed(tick,60000);}
 protected void onStop(){handler.removeCallbacks(tick);super.onStop();}
 void notifyAlerts(JSONObject report){
 JSONObject coordination=report.optJSONObject("coordination");if(coordination==null)return;
 JSONArray alerts=coordination.optJSONArray("alerts");if(alerts==null||alerts.length()==0)return;
 if(android.os.Build.VERSION.SDK_INT>=33&&checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=android.content.pm.PackageManager.PERMISSION_GRANTED)return;
 android.app.NotificationManager nm=(android.app.NotificationManager)getSystemService(NOTIFICATION_SERVICE);
 if(android.os.Build.VERSION.SDK_INT>=24&&!nm.areNotificationsEnabled())return;
 String signature=alerts.toString();android.content.SharedPreferences prefs=getSharedPreferences("alerts",0);if(signature.equals(prefs.getString("last","")))return;
 if(android.os.Build.VERSION.SDK_INT>=26)nm.createNotificationChannel(new android.app.NotificationChannel("risk","Alertes simulation",android.app.NotificationManager.IMPORTANCE_DEFAULT));
 android.app.Notification.Builder b=android.os.Build.VERSION.SDK_INT>=26?new android.app.Notification.Builder(this,"risk"):new android.app.Notification.Builder(this);
 nm.notify(1,b.setSmallIcon(android.R.drawable.stat_notify_error).setContentTitle("AI Finance — alerte simulation").setContentText(alerts.optString(0)).setStyle(new android.app.Notification.BigTextStyle().bigText(signature)).setAutoCancel(true).build());prefs.edit().putString("last",signature).apply();
 }
 void load(){refresh.setEnabled(false);new Thread(()->{try{
 URL url=new URL("https://raw.githubusercontent.com/filomilo001/AI-FINANCE/main/state/report.json?t="+System.currentTimeMillis());
 HttpURLConnection c=(HttpURLConnection)url.openConnection();c.setConnectTimeout(15000);c.setReadTimeout(15000);c.setUseCaches(false);
 JSONObject report;
 try{if(c.getResponseCode()!=200)throw new IOException("Rapport serveur indisponible : HTTP "+c.getResponseCode());
 ByteArrayOutputStream out=new ByteArrayOutputStream();try(InputStream in=c.getInputStream()){byte[] buf=new byte[4096];int n;while((n=in.read(buf))!=-1)out.write(buf,0,n);}report=new JSONObject(out.toString("UTF-8"));}finally{c.disconnect();}
 if(report.getBoolean("real_trading")||!report.getString("mode").equals("simulation"))throw new IOException("Mode inattendu");
 StringBuilder s=new StringBuilder("SIMULATION UNIQUEMENT — 0 CHF réel\nRapport UTC : "+report.getString("updated_at")+"\nSource : CoinGecko / GitHub Actions\n");
 if(!report.isNull("market_error"))s.append("ATTENTION : ").append(report.getString("market_error")).append("\nValeurs potentiellement anciennes.\n");
 JSONArray a=report.getJSONArray("portfolios");
 for(int i=0;i<a.length();i++){JSONObject p=a.getJSONObject(i);s.append(String.format(Locale.FRANCE,"\n%s — %s\nCapital : %.2f CHF | P&L : %+.2f CHF\nCash : %.2f CHF | Frais : %.2f CHF\nDrawdown : %.2f %%\nCours : %.2f CHF (%s)\nAction : %s | Signal : %s\n",p.getString("asset"),p.getString("strategy"),p.getDouble("equity"),p.getDouble("equity")-1000,p.getDouble("cash"),p.getDouble("fees"),100*p.getDouble("drawdown"),p.getDouble("price"),new java.util.Date(p.getLong("stamp")*1000),p.getString("action"),p.getString("pending")));}
 JSONArray research=report.getJSONArray("research");s.append("\nLABORATOIRE DES RISQUES\n");
 for(int i=0;i<research.length();i++){JSONObject p=research.getJSONObject(i),risk=p.getJSONObject("risk");s.append(p.getString("asset")).append(" / ").append(p.getString("strategy")).append(" : réserve ").append(risk.getBoolean("reserve_ok")?"OK":"ALERTE").append(" ; stress -100 % : ").append(risk.getJSONObject("stress_equity").getDouble("1")).append(" CHF\n");}
 JSONObject team=report.optJSONObject("ai_team");
 s.append("\nAGENTS IA\n");
 if(team!=null){s.append("Statut : ").append(team.optString("status")).append("\n");JSONArray agents=team.optJSONArray("agents");if(agents!=null)for(int i=0;i<agents.length();i++){JSONObject agent=agents.getJSONObject(i);s.append(agent.optString("role")).append(" : ").append(agent.optString("status")).append("\n").append(agent.optString("analysis")).append("\n");}}
 JSONObject market=report.optJSONObject("equity_market");
 s.append("\nACTIONS ET ETF — observation uniquement\n");
 if(market!=null){s.append("Statut : ").append(market.optString("status")).append("\n");JSONObject quotes=market.optJSONObject("quotes");if(quotes!=null){java.util.Iterator<String> keys=quotes.keys();while(keys.hasNext()){String key=keys.next();JSONObject q=quotes.getJSONObject(key);s.append(q.optString("symbol")).append(" : ").append(q.optDouble("chf")).append(" CHF — ").append(new java.util.Date(q.optLong("last_updated_at")*1000)).append("\n");}}}
 JSONArray improvements=report.optJSONArray("improvement");s.append("\nAMÉLIORATION CONTINUE\n");
 if(improvements!=null)for(int i=0;i<improvements.length();i++){JSONObject p=improvements.getJSONObject(i);s.append(p.optString("asset")).append(" / ").append(p.optString("strategy")).append(" : ").append(p.optString("proposal")).append("\nAlertes : ").append(p.optJSONArray("warnings")).append("\n");}
 JSONArray experiments=report.optJSONArray("experiments");s.append("\nLABORATOIRE — EXPÉRIENCES\n");
 if(experiments!=null)for(int i=0;i<experiments.length();i++){JSONObject e=experiments.getJSONObject(i);s.append(e.optString("asset")).append(" : ").append(e.optString("status")).append("\n");if("insufficient_data".equals(e.optString("status"))){s.append(e.optInt("observations")).append(" / ").append(e.optInt("required")).append(" observations\n");}else{JSONObject test=e.optJSONObject("test"),base=e.optJSONObject("benchmark");s.append(e.optString("strategy")).append(" ; seuil ").append(e.optDouble("threshold")*100).append(" %\n");if(test!=null&&base!=null)s.append(String.format(Locale.FRANCE,"Évaluation : %.2f CHF | Référence : %.2f CHF | Drawdown : %.2f %%\n",test.optDouble("equity"),base.optDouble("equity"),100*test.optDouble("drawdown")));s.append("Aucune promotion automatique.\n");}}
 if(a.length()==0)s.append("\nAucun portefeuille initialisé.");
 JSONArray hist=report.optJSONArray("history");
 runOnUiThread(()->{status.setText(s.toString());notifyAlerts(report);charts.removeAllViews();if(hist!=null)for(int i=0;i<hist.length();i++){JSONObject item=hist.optJSONObject(i);if(item==null)continue;TextView label=new TextView(this);label.setText(item.optString("asset")+" / "+item.optString("strategy"));charts.addView(label);charts.addView(new EquityChart(this,item.optJSONArray("points")),new LinearLayout.LayoutParams(-1,150));}refresh.setEnabled(true);});
 }catch(Exception e){runOnUiThread(()->{status.setText("Aucun rapport vérifié disponible. "+e.getMessage());refresh.setEnabled(true);});}}).start();}
}
