#!/usr/bin/env python3
"""
Áp giao diện "Nhà TV" lên mã nguồn SmartTube gốc (yuliskov/SmartTube).

Cách dùng:  python3 nhatv/apply.py <thư mục SmartTube gốc>

- Chép các file trong nhatv/overlay/ vào mã nguồn.
- Sửa một số chỗ bằng cách thay đoạn văn bản (mỗi chỗ có "mốc"). Nếu tác giả đổi mã làm mất mốc,
  script dừng với thông báo rõ ràng để sửa lại bản vá (GitHub Actions sẽ báo lỗi, không build bản hỏng).
"""
import os
import shutil
import sys

GOC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
DAY = os.path.dirname(os.path.abspath(__file__))
loi = []


def sua(duong_dan, cu, moi, so_lan=1):
    f = os.path.join(GOC, duong_dan)
    s = open(f, encoding='utf-8').read()
    if moi in s:
        return  # đã áp rồi
    n = s.count(cu)
    if n < so_lan:
        loi.append(f'{duong_dan}: không thấy mốc ({n}/{so_lan}): {cu[:80]!r}')
        return
    s = s.replace(cu, moi)
    open(f, 'w', encoding='utf-8').write(s)


# 1. Chép file mới
for goc, _, files in os.walk(os.path.join(DAY, 'overlay')):
    for ten in files:
        nguon = os.path.join(goc, ten)
        dich = os.path.join(GOC, os.path.relpath(nguon, os.path.join(DAY, 'overlay')))
        os.makedirs(os.path.dirname(dich), exist_ok=True)
        shutil.copyfile(nguon, dich)

# 2. Biểu tượng app: dùng lại của bản stable
st = os.path.join(GOC, 'smarttubetv/src/ststable/res')
for thu_muc in os.listdir(st):
    if thu_muc.startswith('mipmap'):
        for ten in os.listdir(os.path.join(st, thu_muc)):
            dich = os.path.join(GOC, 'smarttubetv/src/stnhatv/res', thu_muc, ten)
            if os.path.exists(os.path.join(DAY, 'overlay/smarttubetv/src/stnhatv/res', thu_muc, ten)):
                continue  # bản Nhà TV có ảnh riêng (vd. bỏ logo "S")
            os.makedirs(os.path.dirname(dich), exist_ok=True)
            shutil.copyfile(os.path.join(st, thu_muc, ten), dich)

# 3. Thêm bản dựng (flavor) "stnhatv": app riêng org.smarttube.nhatv, dùng thư viện của bản stable
sua('smarttubetv/build.gradle',
    '''        ststable {
            applicationId "org.smarttube.stable"
            targetSdkVersion project.properties.compileSdkVersion
        }''',
    '''        ststable {
            applicationId "org.smarttube.stable"
            targetSdkVersion project.properties.compileSdkVersion
        }
        stnhatv {
            // Nhà TV: giao diện riêng, cài song song với SmartTube gốc
            applicationId "org.smarttube.nhatv"
            targetSdkVersion project.properties.compileSdkVersion
            matchingFallbacks = ['ststable']
            versionCode defaultConfig.versionCode * 100 + (project.findProperty('nhatvRev') ?: '1').toInteger()
        }''')
sua('smarttubetv/build.gradle',
    'getGradle().getStartParameter().getTaskRequests().toString().contains("Ststable")',
    '(getGradle().getStartParameter().getTaskRequests().toString().contains("Ststable") || getGradle().getStartParameter().getTaskRequests().toString().contains("Stnhatv"))')

# 4. Nền đổ màu theo ảnh video đang chọn + nền mặc định tối có màu
UBM = 'smarttubetv/src/main/java/com/liskovsoft/smartyoutubetv2/tv/ui/common/UriBackgroundManager.java'
sua(UBM,
    '''    public void setBackgroundFrom(Video item) {
        // Selectively change background picture
    }''',
    '''    public void setBackgroundFrom(Video item) {
        // Nhà TV: đổ màu nền theo ảnh video đang chọn
        if (item != null && mBackgroundManager != null && mBackgroundURI == null) {
            NhaTvMau.doiTheoAnh(mActivity, mBackgroundManager, item.cardImageUrl);
        }
    }''')
sua(UBM,
    'mDefaultBackground = ContextCompat.getDrawable(mActivity, Helpers.getThemeAttr(mActivity, R.attr.shelfBackground));',
    'mDefaultBackground = NhaTvMau.nenGoc(mActivity); // Nhà TV: nền tối có màu')

# 5. Thanh bên: tấm kính mờ bo góc thay cho màu đặc
HSF = 'leanback-1.0.0/src/main/java/androidx/leanback/app/HeadersSupportFragment.java'
sua(HSF,
    '''        if (mBackgroundColorSet) {
            listView.setBackgroundColor(mBackgroundColor);
            updateFadingEdgeToBrandColor(mBackgroundColor);
        } else {''',
    '''        if (mBackgroundColorSet) {
            nhatvNenKinh(listView, view);
        } else {''')
sua(HSF,
    '''        if (getVerticalGridView() != null) {
            getVerticalGridView().setBackgroundColor(mBackgroundColor);
            updateFadingEdgeToBrandColor(mBackgroundColor);
        }
    }''',
    '''        if (getVerticalGridView() != null && getView() != null) {
            nhatvNenKinh(getVerticalGridView(), getView());
        }
    }

    /** Nhà TV: thanh bên dạng kính mờ, bo góc phải, viền mảnh; bỏ dải mờ ở mép. */
    private static void nhatvNenKinh(View listView, View goc) {
        float dp = listView.getResources().getDisplayMetrics().density;
        android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                new int[]{0xD9151724, 0xC20E0F18});
        g.setCornerRadii(new float[]{0, 0, 28 * dp, 28 * dp, 28 * dp, 28 * dp, 0, 0});
        g.setStroke(Math.max(1, Math.round(dp)), 0x1FFFFFFF);
        listView.setBackground(g);
        View vien = goc.findViewById(R.id.fade_out_edge);
        if (vien != null) vien.setVisibility(View.GONE);
    }''')

# 6. Mục thanh bên: viên thuốc đổ màu khi chọn, nền mờ cho mục hiện tại
IHP = 'smarttubetv/src/main/java/com/liskovsoft/smartyoutubetv2/tv/presenter/IconHeaderItemPresenter.java'
sua(IHP,
    '''        View view = inflater.inflate(R.layout.icon_header_item, null);
        view.setAlpha(mUnselectedAlpha); // Initialize icons to be at half-opacity.''',
    '''        View view = inflater.inflate(R.layout.icon_header_item, null);
        // Nhà TV: mục dạng viên thuốc bo tròn
        mUnselectedAlpha = Math.max(mUnselectedAlpha, 0.7f);
        float dp = viewGroup.getResources().getDisplayMetrics().density;
        view.setBackgroundResource(R.drawable.nhatv_header_bg);
        view.setPadding(Math.round(14 * dp), Math.round(9 * dp), Math.round(14 * dp), Math.round(9 * dp));
        if (view instanceof android.widget.LinearLayout) {
            ((android.widget.LinearLayout) view).setGravity(android.view.Gravity.CENTER_VERTICAL);
        }
        view.setAlpha(mUnselectedAlpha); // Initialize icons to be at half-opacity.''')
sua(IHP,
    '''        holder.view.setAlpha(mUnselectedAlpha + holder.getSelectLevel() *
                (1.0f - mUnselectedAlpha));''',
    '''        holder.view.setAlpha(mUnselectedAlpha + holder.getSelectLevel() *
                (1.0f - mUnselectedAlpha));
        holder.view.setActivated(holder.getSelectLevel() > 0.5f); // Nhà TV: tô nền mục hiện tại''')

# 7. Thẻ video: bỏ khối nền dưới tiêu đề (chữ nằm thẳng trên nền màu), viền sáng quanh ảnh khi chọn
VCP = 'smarttubetv/src/main/java/com/liskovsoft/smartyoutubetv2/tv/presenter/VideoCardPresenter.java'
sua(VCP,
    'cardView.setBackgroundColor(mDefaultBackgroundColor); // background is temporarily visible during animations',
    'cardView.setBackgroundColor(android.graphics.Color.TRANSPARENT); // Nhà TV: thẻ trong suốt')
sua(VCP,
    '''        View infoField = view.findViewById(R.id.info_field);
        if (infoField != null) {
            infoField.setBackgroundColor(backgroundColor);
        }''',
    '''        View infoField = view.findViewById(R.id.info_field);
        if (infoField != null) {
            infoField.setBackgroundColor(android.graphics.Color.TRANSPARENT); // Nhà TV
        }
        textColor = selected ? 0xFFFFFFFF : 0xB3FFFFFF; // Nhà TV: chữ trắng trên nền màu
        if (android.os.Build.VERSION.SDK_INT >= 23 && view.getMainImageView() != null) {
            view.getMainImageView().setForeground(selected
                    ? androidx.core.content.ContextCompat.getDrawable(view.getContext(), R.drawable.nhatv_card_ring) : null);
        }''')

# 7b. Tắt bóng đổ dưới thẻ (thẻ trong suốt nên bóng lộ thành khối tối; tắt cũng nhẹ máy hơn)
sua('smarttubetv/src/main/java/com/liskovsoft/smartyoutubetv2/tv/presenter/CustomListRowPresenter.java',
    '        super(ViewUtil.FOCUS_ZOOM_FACTOR, ViewUtil.FOCUS_DIMMER_ENABLED);\n        setSelectEffectEnabled',
    '        super(ViewUtil.FOCUS_ZOOM_FACTOR, ViewUtil.FOCUS_DIMMER_ENABLED);\n        setShadowEnabled(false); // Nhà TV\n        setSelectEffectEnabled')
sua('smarttubetv/src/main/java/com/liskovsoft/smartyoutubetv2/tv/presenter/CustomVerticalGridPresenter.java',
    '        super(ViewUtil.FOCUS_ZOOM_FACTOR, ViewUtil.FOCUS_DIMMER_ENABLED);\n\n        mLayoutResId = layoutResId;',
    '        super(ViewUtil.FOCUS_ZOOM_FACTOR, ViewUtil.FOCUS_DIMMER_ENABLED);\n        setShadowEnabled(false); // Nhà TV\n\n        mLayoutResId = layoutResId;')

# 7c. Phông chữ Be Vietnam Pro cho cả app (nạp ngay khi app khởi động)
sua('smarttubetv/src/main/java/com/liskovsoft/smartyoutubetv2/tv/ui/main/MainApplication.java',
    '    public void onCreate() {\n        super.onCreate();\n',
    '    public void onCreate() {\n        super.onCreate();\n        com.liskovsoft.smartyoutubetv2.tv.ui.common.NhaTvFont.ap(this); // Nhà TV: phông chữ\n'
    '        com.liskovsoft.smartyoutubetv2.common.nhatv.NhaTvCaiDat.dangKy(this); // Nhà TV: cài đặt gọn mặc định\n')

# 7c. Phông chữ: bỏ Roboto Condensed (chữ hẹp, nhìn chán) → Roboto thường như YouTube; tiêu đề đậm vừa (medium)
LBV = 'leanback-1.0.0/src/main/res/values/values.xml'
sua(LBV,
    '''    <style name="TextAppearance.Leanback" parent="TextAppearance.LeanbackBase">
        <!-- Any text appearance overrides go here. -->
        <item name="android:fontFamily">sans-serif-condensed</item>''',
    '''    <style name="TextAppearance.Leanback" parent="TextAppearance.LeanbackBase">
        <!-- Any text appearance overrides go here. -->
        <item name="android:fontFamily">sans-serif</item><!-- Nhà TV -->''')
sua(LBV,
    '''    <style name="TextAppearance.Leanback.Header" parent="TextAppearance.Leanback">
        <item name="android:textSize">@dimen/lb_browse_header_text_size</item>''',
    '''    <style name="TextAppearance.Leanback.Header" parent="TextAppearance.Leanback">
        <item name="android:fontFamily">sans-serif-medium</item><!-- Nhà TV -->
        <item name="android:textSize">@dimen/lb_browse_header_text_size</item>''')
sua(LBV,
    '''    <style name="TextAppearance.Leanback.ImageCardView.Title">
        <item name="android:textColor">@color/lb_basic_card_title_text_color</item>''',
    '''    <style name="TextAppearance.Leanback.ImageCardView.Title">
        <item name="android:fontFamily">sans-serif-medium</item><!-- Nhà TV -->
        <item name="android:textColor">@color/lb_basic_card_title_text_color</item>''')
f_the = os.path.join(GOC, 'smarttubetv/src/main/res/layout/lb_video_card_view.xml')
if os.path.isfile(f_the):
    t = open(f_the, encoding='utf-8').read()
    t = t.replace('android:fontFamily="sans-serif-condensed"', 'android:fontFamily="sans-serif-medium"', 1)
    t = t.replace('android:fontFamily="sans-serif-condensed"', 'android:fontFamily="sans-serif"')
    open(f_the, 'w', encoding='utf-8').write(t)

# 9. Giao diện phát video
#  9a. Nền mờ khi hiện điều khiển: trong suốt phía trên → tối phía dưới (thay lớp đen phủ đều)
sua('leanback-1.0.0/src/main/java/androidx/leanback/app/PlaybackSupportFragment.java',
    '            mBackgroundView.setBackground(new ColorDrawable(color));',
    '            if (color == Color.TRANSPARENT) {\n'
    '                mBackgroundView.setBackground(new ColorDrawable(color));\n'
    '            } else {\n'
    '                // Nhà TV: video vẫn thấy rõ phía trên, phía dưới tối để chữ/nút dễ đọc\n'
    '                mBackgroundView.setBackground(new android.graphics.drawable.GradientDrawable(\n'
    '                        android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,\n'
    '                        new int[]{0x26000000, 0x59000000, 0xD9000000}));\n'
    '            }')
#  9b. Thanh tiến trình: rãnh trắng mờ, phần đã xem đổ màu đỏ sang hồng, nút tròn trắng
SB = 'smarttubetv/src/main/java/com/liskovsoft/smartyoutubetv2/tv/ui/mod/leanback/misc/SeekBar.java'
sua(SB,
    '        mBackgroundPaint.setColor(Color.GRAY);\n        mSecondProgressPaint.setColor(Color.LTGRAY);',
    '        mBackgroundPaint.setColor(0x40FFFFFF); // Nhà TV\n        mSecondProgressPaint.setColor(0x73FFFFFF); // Nhà TV')
sua(SB,
    '        canvas.drawRoundRect(mProgressRect, radius, radius, mProgressPaint);',
    '        if (mProgressRect.right > mProgressRect.left && mProgressPaint.getColor() == Color.RED) {\n'
    '            // Nhà TV: đổ màu đỏ sang hồng\n'
    '            mProgressPaint.setShader(new android.graphics.LinearGradient(mBackgroundRect.left, 0, mBackgroundRect.right, 0,\n'
    '                    0xFFFF1744, 0xFFFF4D9D, android.graphics.Shader.TileMode.CLAMP));\n'
    '        } else {\n'
    '            mProgressPaint.setShader(null);\n'
    '        }\n'
    '        canvas.drawRoundRect(mProgressRect, radius, radius, mProgressPaint);')
#  9c. Nút điều khiển: khi chọn = vòng tròn trắng, biểu tượng đổi màu tối (kiểu YouTube TV)
sua('leanback-1.0.0/src/main/java/androidx/leanback/widget/ControlButtonPresenterSelector.java',
    '            View v = LayoutInflater.from(parent.getContext())\n'
    '                    .inflate(mLayoutResourceId, parent, false);\n'
    '            return new ActionViewHolder(v);',
    '            View v = LayoutInflater.from(parent.getContext())\n'
    '                    .inflate(mLayoutResourceId, parent, false);\n'
    '            final ActionViewHolder vh = new ActionViewHolder(v);\n'
    '            if (vh.mFocusableView != null && vh.mIcon != null) {\n'
    '                // Nhà TV: biểu tượng tối trên nền trắng khi được chọn (ảnh kênh giữ nguyên màu)\n'
    '                vh.mFocusableView.setOnFocusChangeListener(new View.OnFocusChangeListener() {\n'
    '                    @Override\n'
    '                    public void onFocusChange(View x, boolean co) {\n'
    '                        android.graphics.drawable.Drawable d = vh.mIcon.getDrawable();\n'
    '                        if (co && !(d instanceof android.graphics.drawable.BitmapDrawable)) {\n'
    '                            vh.mIcon.setColorFilter(0xFF111318, android.graphics.PorterDuff.Mode.SRC_IN);\n'
    '                        } else {\n'
    '                            vh.mIcon.clearColorFilter();\n'
    '                        }\n'
    '                    }\n'
    '                });\n'
    '            }\n'
    '            return vh;')
#  9d. Tên video khi phát: chữ đậm vừa thay vì chữ mảnh
f_lbv = os.path.join(GOC, LBV)
t = open(f_lbv, encoding='utf-8').read()
i = t.find('<style name="TextAppearance.Leanback.DetailsDescriptionTitle">')
if i >= 0:
    j = t.find('</style>', i)
    t = t[:i] + t[i:j].replace('sans-serif-light', 'sans-serif-medium') + t[j:]
    open(f_lbv, 'w', encoding='utf-8').write(t)

# 10. Menu / bảng cài đặt hiện đại: tấm kính tối bo góc, mục chọn là viên thuốc đổ màu; tiêu đề không còn dải màu đặc
for ten in ['leanback_preference_fragment.xml', 'leanback_list_preference_fragment.xml', 'chat_preference_fragment.xml',
            'leanback_preference.xml', 'leanback_list_preference_item_single.xml', 'leanback_list_preference_item_multi.xml',
            'dialog_list_preference_item_multi.xml']:
    f = os.path.join(GOC, 'smarttubetv/src/main/res/layout', ten)
    if not os.path.isfile(f):
        continue
    t = open(f, encoding='utf-8').read()
    t = t.replace('android:background="@color/lb_preference_decor_list_background"', 'android:background="@drawable/nhatv_panel_bg"')
    t = t.replace('android:background="?attr/defaultBrandColor"', 'android:background="@android:color/transparent"')
    t = t.replace('android:elevation="@dimen/lb_preference_decor_title_container_elevation"', 'android:elevation="0dp"')
    t = t.replace('android:background="?android:attr/selectableItemBackground"', 'android:background="@drawable/nhatv_item_bg"')
    open(f, 'w', encoding='utf-8').write(t)

# 11. Chuyển cảnh mượt giữa các màn (trước đây tắt hẳn → giật cục)
f = os.path.join(GOC, 'smarttubetv/src/main/res/values/styles.xml')
t = open(f, encoding='utf-8').read()
t = t.replace('<item name="android:windowAnimationStyle">@null</item>', '<item name="android:windowAnimationStyle">@style/NhaTvChuyenCanh</item>')
open(f, 'w', encoding='utf-8').write(t)

# 8. google-services.json: thêm mục cho gói org.smarttube.nhatv (chép từ bản stable)
import copy
import json
gs = os.path.join(GOC, 'smarttubetv/google-services.json')
if os.path.isfile(gs):
    d = json.load(open(gs, encoding='utf-8'))
    ten = [c['client_info']['android_client_info']['package_name'] for c in d.get('client', [])]
    if 'org.smarttube.nhatv' not in ten and 'org.smarttube.stable' in ten:
        moi = copy.deepcopy(d['client'][ten.index('org.smarttube.stable')])
        moi['client_info']['android_client_info']['package_name'] = 'org.smarttube.nhatv'
        d['client'].append(moi)
        json.dump(d, open(gs, 'w', encoding='utf-8'), indent=2)

if loi:
    print('KHÔNG ÁP ĐƯỢC BẢN VÁ (mã gốc đã đổi):')
    for l in loi:
        print(' -', l)
    sys.exit(1)

# Thêm import NhaTvMau nếu cần (cùng package nên không cần) – kiểm tra cuối
print('Đã áp giao diện Nhà TV vào', GOC)
