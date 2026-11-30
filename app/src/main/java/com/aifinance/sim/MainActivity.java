package com.aifinance.sim;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
public class MainActivity extends Activity {
 public void onCreate(Bundle b) { super.onCreate(b); LinearLayout l=new LinearLayout(this); l.setOrientation(1); l.setPadding(32,64,32,32); setContentView(l);
 TextView h=new TextView(this); h.setText("AI FINANCE — Prototype"); h.setTextSize(26); l.addView(h);
 TextView t=new TextView(this); t.setText("Mode simulation\nCapital initial : 1 000 CHF\nRéserve : 750 CHF\nBudget risque : 250 CHF\nAucun ordre exécuté\nFlux de marché non connecté"); t.setTextSize(20); l.addView(t);
 Button sim=new Button(this); sim.setText("État de la simulation"); sim.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setMessage("En attente du moteur et des données de marché. Aucun résultat simulé.").setPositiveButton("OK",null).show()); l.addView(sim);
 Button real=new Button(this); real.setText("Mode réel — verrouillé"); real.setEnabled(false); l.addView(real);
 }
}