package com.aifinance.sim;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
import android.view.*;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import org.json.*;
import java.net.*;
import java.io.*;
import java.util.Locale;
public class MainActivity extends Activity {
 final int BG=0xffeef3f6,INK=0xff173442,GREEN=0xff087e68,MUTED=0xff536b78;
 LinearLayout body,nav; ScrollView scroll; TextView freshness; Button refresh;
 android.speech.tts.TextToSpeech voice; boolean voiceReady=false; EditText command; TextView answer; String lastAnswer="";
 JSONObject data; String page="Accueil"; boolean busy=false; String error="";
 final android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper());
 final Runnable tick=new Runnable(){public void run(){load();handler.postDelayed(this,60000);}};
 int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
 LinearLayout column(){LinearLayout l=new LinearLayout(this);l.setOrientation(1);return l;}
 TextView text(LinearLayout parent,String value,int size,int color,boolean bold){TextView t=new TextView(this);t.setText(value);t.setTextSize(size);t.setTextColor(color);if(bold)t.setTypeface(null,Typeface.BOLD);t.setPadding(0,dp(4),0,dp(4));parent.addView(t);return t;}
 GradientDrawable bg(int color){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(14));return d;}
 LinearLayout card(String title){LinearLayout l=column();l.setBackground(bg(0xffffffff));l.setPadding(dp(16),dp(12),dp(16),dp(12));LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);p.bottomMargin=dp(12);body.addView(l,p);text(l,title,16,INK,true);return l;}
 String money(double n){return Double.isFinite(n)?String.format(Locale.FRANCE,"%,.2f CHF",n):"—";}
 String tr(String s){switch(s){case "WAIT":return "Attente";case "BUY":return "Achat";case "SELL":return "Vente";case "benchmark":return "Référence";case "momentum":return "Tendance";case "contrarian":return "Contrarienne";case "disabled_or_market_unavailable":return "En attente ou données indisponibles";case "not_configured":return "API non configurée";case "insufficient_data":return "Historique insuffisant";case "completed":return "Analyses terminées";case "budget_not_verified":return "Budget non validé";case "partial":return "Résultat partiel";default:return s;}}
 JSONArray arr(String k){JSONArray a=data==null?null:data.optJSONArray(k);return a==null?new JSONArray():a;}
 public void onCreate(Bundle b){super.onCreate(b);voice=new android.speech.tts.TextToSpeech(this,s->{voiceReady=s==android.speech.tts.TextToSpeech.SUCCESS;if(voiceReady)voice.setLanguage(Locale.FRANCE);});getWindow().setStatusBarColor(INK);getWindow().setNavigationBarColor(0xffffffff);
 LinearLayout root=column();root.setBackgroundColor(BG);root.setPadding(dp(12),dp(12),dp(12),dp(8));setContentView(root);
 text(root,"AI FINANCE",25,INK,true);text(root,"SIMULATION  •  0 CHF investi réellement",13,GREEN,true);
 freshness=text(root,"Chargement du rapport…",12,MUTED,false);
 refresh=new Button(this);refresh.setText("Actualiser");root.addView(refresh);refresh.setOnClickListener(v->load());
 HorizontalScrollView tabs=new HorizontalScrollView(this);tabs.setHorizontalScrollBarEnabled(false);nav=new LinearLayout(this);tabs.addView(nav);root.addView(tabs);
 for(String name:new String[]{"Accueil","Marchés","Portefeuilles","Agents IA","Copilot","Risques","Laboratoire","Rapports","Réglages"}){Button btn=new Button(this);btn.setAllCaps(false);btn.setText(name);nav.addView(btn);btn.setOnClickListener(v->{page=name;render();scroll.scrollTo(0,0);});}
 scroll=new ScrollView(this);body=column();body.setPadding(0,dp(12),0,0);scroll.addView(body);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));render();load();}
 protected void onStart(){super.onStart();handler.postDelayed(tick,60000);}
 protected void onStop(){handler.removeCallbacks(tick);super.onStop();}
 void render(){body.removeAllViews();for(int i=0;i<nav.getChildCount();i++){Button b=(Button)nav.getChildAt(i);boolean selected=page.contentEquals(b.getText());b.setTextColor(selected?0xffffffff:INK);b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(selected?GREEN:0xffffffff));}
 text(body,page,23,INK,true);
 if(!error.isEmpty())text(card("Connexion"),error,14,0xffa33a27,false);
 if(page.equals("Copilot")){LinearLayout c=card("Assistant local • commandes de consultation");text(c,"Dictée Android et réponse vocale. Connexion conversationnelle IA non activée.",14,MUTED,false);command=new EditText(this);command.setHint("Ex. : montre les risques");c.addView(command);Button send=new Button(this);send.setText("Envoyer");c.addView(send);send.setOnClickListener(v->handleCommand(command.getText().toString()));Button mic=new Button(this);mic.setText("Parler");c.addView(mic);mic.setOnClickListener(v->{try{android.content.Intent i=new android.content.Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH);i.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_MODEL,android.speech.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);i.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE,"fr-FR");startActivityForResult(i,42);}catch(Exception e){Toast.makeText(this,"Reconnaissance vocale indisponible",Toast.LENGTH_LONG).show();}});answer=text(c,lastAnswer,16,INK,false);Button stop=new Button(this);stop.setText("Arrêter la lecture");c.addView(stop);stop.setOnClickListener(v->{if(voice!=null)voice.stop();});return;}
 if(page.equals("Réglages")){LinearLayout c=card("Sécurité");text(c,"Mode réel verrouillé. Aucun ordre réel possible.",16,INK,true);Button n=new Button(this);n.setText("Autoriser les alertes locales");c.addView(n);n.setOnClickListener(v->{if(android.os.Build.VERSION.SDK_INT>=33)requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},10);});return;}
 if(data==null){text(card("En attente"),"Aucun rapport serveur disponible.",16,MUTED,false);return;}
 JSONArray portfolios=arr("portfolios");
 if(page.equals("Accueil")){LinearLayout c=card("Capital initial par stratégie");text(c,"1 000 CHF",32,INK,true);text(c,"750 CHF de réserve • "+portfolios.length()+" portefeuilles indépendants",14,MUTED,false);
 JSONObject team=data.optJSONObject("ai_team");text(card("Équipe IA"),team==null?"En attente":tr(team.optString("status")),16,GREEN,true);
 for(int i=0;i<portfolios.length();i++)portfolio(portfolios.optJSONObject(i),false);return;}
 if(page.equals("Portefeuilles")){for(int i=0;i<portfolios.length();i++)portfolio(portfolios.optJSONObject(i),true);return;}
 if(page.equals("Marchés")){java.util.HashSet<String> seen=new java.util.HashSet<>();for(int i=0;i<portfolios.length();i++){JSONObject p=portfolios.optJSONObject(i);if(p!=null&&seen.add(p.optString("asset"))){LinearLayout c=card(p.optString("asset"));text(c,money(p.optDouble("price")),26,INK,true);text(c,new java.util.Date(p.optLong("stamp")*1000).toString(),12,MUTED,false);}}JSONObject eq=data.optJSONObject("equity_market");LinearLayout c=card("Actions et ETF • observation");if(eq!=null){text(c,tr(eq.optString("status")),14,MUTED,false);JSONObject q=eq.optJSONObject("quotes");if(q!=null){java.util.Iterator<String> keys=q.keys();while(keys.hasNext()){JSONObject v=q.optJSONObject(keys.next());if(v!=null)text(c,v.optString("symbol")+" : "+money(v.optDouble("chf")),16,INK,true);}}}return;}
 if(page.equals("Agents IA")){JSONObject team=data.optJSONObject("ai_team");if(team!=null){text(card("État de l'équipe"),tr(team.optString("status")),16,INK,true);JSONArray a=team.optJSONArray("agents");if(a!=null)for(int i=0;i<a.length();i++){JSONObject p=a.optJSONObject(i);if(p!=null)text(card(p.optString("role")),tr(p.optString("status"))+"\n"+p.optString("analysis"),15,INK,false);}}return;}
 if(page.equals("Risques")){for(int i=0;i<arr("research").length();i++){JSONObject p=arr("research").optJSONObject(i);if(p==null)continue;JSONObject risk=p.optJSONObject("risk");if(risk==null)continue;LinearLayout c=card(p.optString("asset")+" • "+tr(p.optString("strategy")));text(c,risk.optBoolean("reserve_ok")?"Réserve respectée":"ALERTE réserve",17,risk.optBoolean("reserve_ok")?GREEN:0xffa33a27,true);JSONObject stress=risk.optJSONObject("stress_equity");if(stress!=null)for(String k:new String[]{"0.1","0.25","0.5","1"})text(c,"Choc −"+(int)(Double.parseDouble(k)*100)+" % : "+money(stress.optDouble(k)),14,INK,false);}return;}
 if(page.equals("Laboratoire")){for(int i=0;i<arr("experiments").length();i++){JSONObject e=arr("experiments").optJSONObject(i);if(e==null)continue;LinearLayout c=card(e.optString("asset"));text(c,tr(e.optString("status")),16,INK,true);if(e.has("required")){ProgressBar p=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);p.setMax(e.optInt("required",48));p.setProgress(e.optInt("observations"));c.addView(p);text(c,e.optInt("observations")+" / "+e.optInt("required")+" observations",14,MUTED,false);}else{JSONObject test=e.optJSONObject("test"),ref=e.optJSONObject("benchmark");if(test!=null&&ref!=null)text(c,"Évaluation : "+money(test.optDouble("equity"))+"\nRéférence : "+money(ref.optDouble("equity")),16,INK,false);}}for(int i=0;i<arr("improvement").length();i++){JSONObject e=arr("improvement").optJSONObject(i);if(e!=null)text(card(e.optString("asset")+" • "+tr(e.optString("strategy"))),e.optString("proposal"),14,INK,false);}return;}
 if(page.equals("Rapports")){for(int i=0;i<arr("history").length();i++){JSONObject h=arr("history").optJSONObject(i);if(h==null)continue;LinearLayout c=card(h.optString("asset")+" • "+tr(h.optString("strategy")));JSONObject daily=h.optJSONObject("daily");if(daily!=null){java.util.Iterator<String> keys=daily.keys();while(keys.hasNext()){String day=keys.next();JSONObject d=daily.optJSONObject(day);if(d!=null)text(c,day+" : "+money(d.optDouble("equity")),15,INK,false);}}}}
 }
 protected void onActivityResult(int request,int result,android.content.Intent intent){super.onActivityResult(request,result,intent);if(request==42&&result==RESULT_OK&&intent!=null){java.util.ArrayList<String> words=intent.getStringArrayListExtra(android.speech.RecognizerIntent.EXTRA_RESULTS);if(words!=null&&!words.isEmpty())handleCommand(words.get(0));}}
 protected void onDestroy(){if(voice!=null){voice.stop();voice.shutdown();}super.onDestroy();}
 void handleCommand(String raw){String q=raw.toLowerCase(Locale.FRANCE);String target=null;String response;
 if(q.contains("risque"))target="Risques";else if(q.contains("marché"))target="Marchés";else if(q.contains("portefeuille"))target="Portefeuilles";else if(q.contains("rapport"))target="Rapports";else if(q.contains("laboratoire"))target="Laboratoire";else if(q.contains("agent"))target="Agents IA";
 if(q.matches(".*(achète|acheter|vends|vendre|modifie|change|arrête|arrêter|active|activer|réduis).*")){target=null;response="Cette commande nécessite un contrôle serveur non disponible. Aucun changement effectué.";}
 else if(target!=null){response="Ouverture de "+target;page=target;render();}
 else if(q.contains("résultat")&&data!=null){response="Le rapport contient "+arr("portfolios").length()+" portefeuilles virtuels. Consulte les portefeuilles pour les résultats détaillés.";}
 else response="Je peux ouvrir les marchés, les risques, les portefeuilles, les agents, le laboratoire et les rapports. Le dialogue IA complet reste à connecter.";
 lastAnswer=response;if(page.equals("Copilot")&&answer!=null)answer.setText(response);if(voiceReady)voice.speak(response,android.speech.tts.TextToSpeech.QUEUE_FLUSH,null,"reply");}
 void portfolio(JSONObject p,boolean graph){if(p==null)return;LinearLayout c=card(p.optString("asset")+" • "+tr(p.optString("strategy")));double equity=p.optDouble("equity");text(c,money(equity),25,INK,true);text(c,"Résultat : "+money(equity-1000),17,equity>=1000?GREEN:0xffa33a27,true);text(c,"Liquidités : "+money(p.optDouble("cash"))+"  •  Frais : "+money(p.optDouble("fees")),13,MUTED,false);text(c,"Action : "+tr(p.optString("action"))+"  •  Signal : "+tr(p.optString("pending")),14,INK,false);if(graph)for(int i=0;i<arr("history").length();i++){JSONObject h=arr("history").optJSONObject(i);if(h!=null&&h.optString("asset").equals(p.optString("asset"))&&h.optString("strategy").equals(p.optString("strategy")))c.addView(new EquityChart(this,h.optJSONArray("points")),new LinearLayout.LayoutParams(-1,dp(120)));}}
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

 void load(){if(busy)return;busy=true;refresh.setEnabled(false);new Thread(()->{try{URL url=new URL("https://raw.githubusercontent.com/filomilo001/AI-FINANCE/main/state/report.json?t="+System.currentTimeMillis());HttpURLConnection c=(HttpURLConnection)url.openConnection();c.setConnectTimeout(15000);c.setReadTimeout(15000);c.setUseCaches(false);JSONObject report;try{if(c.getResponseCode()!=200)throw new IOException("HTTP "+c.getResponseCode());ByteArrayOutputStream out=new ByteArrayOutputStream();try(InputStream in=c.getInputStream()){byte[] buf=new byte[4096];int n;while((n=in.read(buf))!=-1)out.write(buf,0,n);}report=new JSONObject(out.toString("UTF-8"));}finally{c.disconnect();}if(report.getBoolean("real_trading")||!"simulation".equals(report.getString("mode")))throw new IOException("Mode inattendu");runOnUiThread(()->{data=report;error=report.isNull("market_error")?"":"Marché indisponible : données potentiellement anciennes";freshness.setText("Rapport UTC : "+report.optString("updated_at"));render();notifyAlerts(report);busy=false;refresh.setEnabled(true);});}catch(Exception e){runOnUiThread(()->{error="Actualisation impossible. Dernier rapport conservé.";render();busy=false;refresh.setEnabled(true);});}}).start();}
}
