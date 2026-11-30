package com.aifinance.sim;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
import org.json.*;
import java.util.Locale;
public class MainActivity extends Activity {
 TextView status; Button refresh;
 public void onCreate(Bundle b){super.onCreate(b); LinearLayout l=new LinearLayout(this);l.setOrientation(1);l.setPadding(32,64,32,32);setContentView(l);
 TextView h=new TextView(this);h.setText("AI FINANCE — Simulation");h.setTextSize(26);l.addView(h);
 status=new TextView(this);status.setTextSize(17);l.addView(status);
 refresh=new Button(this);refresh.setText("Actualiser les marchés");l.addView(refresh);refresh.setOnClickListener(v->load());
 Button real=new Button(this);real.setText("Mode réel — verrouillé");real.setEnabled(false);l.addView(real);
 status.setText("Capital initial : 1 000 CHF\nRéserve : 750 CHF\nAucun ordre réel.\nSource : CoinGecko. Actualisation à l'ouverture ou sur demande.");load();}
 void load(){refresh.setEnabled(false);new Thread(()->{try{
 JSONObject j=MarketEngine.prices(),p=j.getJSONObject("bitcoin");android.content.SharedPreferences prefs=getSharedPreferences("paper",0);
 JSONObject old=new JSONObject(prefs.getString("btc","{}"));JSONObject next=MarketEngine.step(old,p.getDouble("chf"),p.getLong("last_updated_at"));prefs.edit().putString("btc",next.toString()).apply();
 String s=String.format(Locale.FRANCE,"BTC : %.2f CHF\nETH : %.2f CHF\nCours du : %s\n\nPortefeuille BTC expérimental\nValeur : %.2f CHF\nLiquidités : %.2f CHF\nRésultat : %.2f CHF\nFrais cumulés : %.2f CHF\nDrawdown : %.2f %%\nDernière décision : %s\n\nRègle expérimentale : variation de 1 %% entre observations. Frais simulés 0,5 %% par ordre. Exécution indicative au cours agrégé, sans carnet d'ordres.\nPas de surveillance en arrière-plan.",p.getDouble("chf"),j.getJSONObject("ethereum").getDouble("chf"),new java.util.Date(p.getLong("last_updated_at")*1000),next.getDouble("equity"),next.getDouble("cash"),next.getDouble("equity")-1000,next.getDouble("fees"),next.getDouble("drawdown")*100,next.getString("action"));
 runOnUiThread(()->{status.setText(s);refresh.setEnabled(true);});
 }catch(Exception e){runOnUiThread(()->{status.setText("Données indisponibles : "+e.getMessage()+"\nAucune nouvelle opération. Registre conservé.");refresh.setEnabled(true);});}}).start();}
}
