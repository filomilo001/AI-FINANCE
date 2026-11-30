package com.aifinance.sim;
import java.net.*;
import java.io.*;
import org.json.*;
public final class MarketEngine {
 public static final double INITIAL=1000, RESERVE=750, FEE=.005;
 public static JSONObject prices() throws Exception {
  URL u=new URL("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=chf&include_last_updated_at=true");
  HttpURLConnection c=(HttpURLConnection)u.openConnection(); c.setConnectTimeout(15000); c.setReadTimeout(15000);
  try { if(c.getResponseCode()!=200) throw new IOException("HTTP "+c.getResponseCode());
   ByteArrayOutputStream b=new ByteArrayOutputStream(); try(InputStream in=c.getInputStream()){byte[] buf=new byte[4096];int n;while((n=in.read(buf))!=-1)b.write(buf,0,n);}
   JSONObject j=new JSONObject(b.toString("UTF-8")); for(String id:new String[]{"bitcoin","ethereum"}){JSONObject p=j.getJSONObject(id); double v=p.getDouble("chf"); long age=System.currentTimeMillis()/1000-p.getLong("last_updated_at");if(!Double.isFinite(v)||v<=0||age>900||age< -60)throw new IOException("Cours invalide ou ancien");} return j;
  }finally{c.disconnect();}
 }
 public static JSONObject step(JSONObject old,double price,long stamp) throws Exception {
  if(!Double.isFinite(price)||price<=0)throw new IllegalArgumentException();
  double cash=old.optDouble("cash",INITIAL),qty=old.optDouble("qty",0),prev=old.optDouble("price",0);
  if(stamp<=old.optLong("stamp",0))return old;
  String action="ATTENTE"; double fee=0;
  if(prev>0 && qty==0 && price/prev>1.01 && cash>RESERVE+1){double spend=Math.min(100,cash-RESERVE);fee=spend*FEE;qty=(spend-fee)/price;cash-=spend;action="ACHAT VIRTUEL";}
  else if(qty>0 && price/prev<.99){double gross=qty*price;fee=gross*FEE;cash+=gross-fee;qty=0;action="VENTE VIRTUELLE";}
  double equity=cash+qty*price,peak=Math.max(old.optDouble("peak",INITIAL),equity);
  return new JSONObject().put("cash",cash).put("qty",qty).put("price",price).put("stamp",stamp).put("equity",equity).put("peak",peak).put("drawdown",1-equity/peak).put("fees",old.optDouble("fees",0)+fee).put("action",action);
 }
}
