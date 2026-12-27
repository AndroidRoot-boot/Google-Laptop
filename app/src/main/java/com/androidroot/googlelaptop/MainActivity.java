package com.androidroot.googlelaptop;

import android.app.Activity;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import com.google.android.gms.auth.api.signin.*;
import com.google.android.gms.common.api.ApiException;

public class MainActivity extends Activity {
    int ink=Color.rgb(15,35,68), blue=Color.rgb(31,111,235);
    LinearLayout root, stagesBox, devicesBox;
    EditText address;
    GoogleSignInClient googleClient;
    TextView accountState, stageStatus;
    Handler handler=new Handler(Looper.getMainLooper());

    GradientDrawable bg(int color,int radius) {
        GradientDrawable d=new GradientDrawable(); d.setColor(color); d.setCornerRadius(radius); return d;
    }
    TextView txt(String s,int size,int color,boolean bold) {
        TextView t=new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(color);
        if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD); return t;
    }
    LinearLayout panel() {
        LinearLayout p=new LinearLayout(this); p.setOrientation(1); p.setPadding(20,18,20,18);
        p.setBackground(bg(Color.argb(232,255,255,255),26));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2); lp.setMargins(0,10,0,10);
        root.addView(p,lp); return p;
    }
    Button btn(String s) {
        Button b=new Button(this); b.setText(s); b.setAllCaps(false); b.setTextColor(Color.WHITE);
        b.setTextSize(15); b.setBackground(bg(blue,60)); return b;
    }
    void msg(String h,String s) {
        new android.app.AlertDialog.Builder(this).setTitle(h).setMessage(s).setPositiveButton("ОК",null).show();
    }
    void addStage(String label,String state) {
        TextView row=txt(label+"     "+state,15,ink,true);
        row.setPadding(4,10,4,10); stagesBox.addView(row);
    }
    void showDemoStages() {
        stagesBox.removeAllViews();
        String[] names={"1. File system","2. Storage","3. Simulation","4. Updates","5. Display","6. Success!"};
        for(String n:names) addStage(n,"Ожидание");
        stageStatus.setText("Демонстрация этапов подключения...");
        final int[] i={0};
        Runnable tick=new Runnable() {
            public void run() {
                if(i[0]<names.length) {
                    stagesBox.getChildAt(i[0]).setAlpha(1f);
                    ((TextView)stagesBox.getChildAt(i[0])).setText(names[i[0]]+"     ✓");
                    i[0]++;
                    handler.postDelayed(this,550);
                } else {
                    stageStatus.setText("Демонстрация завершена. Реальное подключение появится после установки Windows-компаньона.");
                    msg("Этапы завершены","Это пока демонстрация интерфейса. Реальное подключение и статус Success! будут подтверждаться только после ответа программы Google Laptop на Windows.");
                }
            }
        };
        handler.postDelayed(tick,250);
    }
    void addDeviceCard(String deviceName,String maker) {
        LinearLayout card=new LinearLayout(this); card.setGravity(Gravity.CENTER_VERTICAL);
        card.setPadding(12,12,12,12); card.setBackground(bg(Color.rgb(239,246,255),22));
        TextView logo=txt(maker.substring(0,Math.min(2,maker.length())).toUpperCase(),18,blue,true);
        logo.setGravity(Gravity.CENTER); logo.setBackground(bg(Color.WHITE,50));
        card.addView(logo,new LinearLayout.LayoutParams(54,54));
        LinearLayout info=new LinearLayout(this); info.setOrientation(1); info.setPadding(12,0,6,0);
        info.addView(txt(deviceName,16,ink,true)); info.addView(txt(maker,13,ink,false));
        card.addView(info,new LinearLayout.LayoutParams(0,-2,1));
        Button details=btn("ⓘ"); card.addView(details,new LinearLayout.LayoutParams(52,52));
        details.setOnClickListener(v->msg("Информация",deviceName+"\nПроизводитель: "+maker));
        Button choose=btn("Выбрать"); LinearLayout.LayoutParams cp=new LinearLayout.LayoutParams(-2,52);cp.setMargins(8,0,0,0);card.addView(choose,cp);
        choose.setOnClickListener(v->msg("Устройство выбрано",deviceName+"\nДля реального подключения нужен запущенный Windows-компаньон."));
        devicesBox.addView(card);
    }

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setStatusBarColor(Color.rgb(13,52,112));
        getWindow().setNavigationBarColor(Color.rgb(13,52,112));
        GoogleSignInOptions options=new GoogleSignInOptions.Builder(GoogleSignInOptions.DEFAULT_SIGN_IN).requestEmail().build();
        googleClient=GoogleSignIn.getClient(this,options);

        ScrollView sc=new ScrollView(this);
        root=new LinearLayout(this); root.setOrientation(1); root.setPadding(22,24,22,24);
        root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
            new int[]{Color.rgb(15,65,135),Color.rgb(70,166,232),Color.rgb(184,226,255)}));
        sc.addView(root); setContentView(sc);

        TextView title=txt("Google Laptop",29,Color.WHITE,true); title.setGravity(Gravity.CENTER);
        root.addView(title,new LinearLayout.LayoutParams(-1,70));
        TextView sub=txt("Подключение к компьютеру",15,Color.WHITE,false); sub.setGravity(Gravity.CENTER);root.addView(sub);

        LinearLayout account=panel(); account.addView(txt("Аккаунт Google",19,ink,true));
        accountState=txt("Войдите в Google Account для продолжения.",14,ink,false);account.addView(accountState);
        Button sign=btn("Войти через Google");account.addView(sign);
        sign.setOnClickListener(v->startActivityForResult(googleClient.getSignInIntent(),7001));

        LinearLayout connect=panel();connect.addView(txt("Подключение по IP",19,ink,true));
        connect.addView(txt("Введи IPv4 или IPv6 компьютера.",14,ink,false));
        address=new EditText(this);address.setSingleLine(true);address.setHint("192.168.1.10 или IPv6");
        address.setBackground(bg(Color.rgb(239,246,255),16));address.setPadding(14,10,14,10);connect.addView(address);
        Button go=btn("Подключиться");connect.addView(go);
        go.setOnClickListener(v->{String ip=address.getText().toString().trim();if(ip.isEmpty()){address.setError("Введи IP-адрес");return;}showDemoStages();});

        LinearLayout progress=panel();progress.addView(txt("Этапы подключения",19,ink,true));
        stageStatus=txt("Введи IP и нажми «Подключиться».",14,ink,false);progress.addView(stageStatus);
        stagesBox=new LinearLayout(this);stagesBox.setOrientation(1);progress.addView(stagesBox);

        LinearLayout found=panel();found.addView(txt("Найденные компьютеры",19,ink,true));
        found.addView(txt("Здесь появятся устройства: иконка производителя, имя ПК или ноутбука, кнопка информации и «Выбрать».",14,ink,false));
        devicesBox=new LinearLayout(this);devicesBox.setOrientation(1);found.addView(devicesBox);
        TextView empty=txt("Пока устройств нет. Запусти поиск после установки Windows-компаньона.",14,ink,false);
        empty.setPadding(4,12,4,4);devicesBox.addView(empty);
        Button scan=btn("Найти компьютеры");found.addView(scan);
        scan.setOnClickListener(v->msg("Поиск компьютеров","Автоматическое обнаружение будет работать после установки Windows-компаньона на компьютер."));
    }

    @Override protected void onActivityResult(int requestCode,int resultCode,android.content.Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(requestCode==7001) {
            try {
                GoogleSignInAccount account=GoogleSignIn.getSignedInAccountFromIntent(data).getResult(ApiException.class);
                accountState.setText("Выполнен вход: "+account.getEmail());
                msg("Google Account","Успешный вход: "+account.getEmail());
            } catch(ApiException e) {
                accountState.setText("Вход не выполнен. Попробуй ещё раз.");
                msg("Ошибка входа","Код ошибки: "+e.getStatusCode()+". Для production-настройки добавь Android OAuth Client в Google Cloud Console (package: com.androidroot.googlelaptop и SHA-1 сертификата).");
            }
        }
    }
}