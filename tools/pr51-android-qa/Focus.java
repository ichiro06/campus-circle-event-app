package com.houkuru.qa.focus;

import android.app.Activity;
import android.app.Instrumentation;
import android.app.UiAutomation;
import android.graphics.Bitmap;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.accessibility.AccessibilityNodeInfo;
import java.io.File;
import java.io.FileOutputStream;

public final class Focus extends Instrumentation {
  private static final String EXPO = "host.exp.exponent";
  private static final String[] TABS = {"ホーム", "検索", "お気に入り", "マイページ"};

  @Override public void onCreate(Bundle args) { super.onCreate(args); start(); }

  private AccessibilityNodeInfo tab(AccessibilityNodeInfo n, String label) {
    if (n == null || !EXPO.contentEquals(n.getPackageName())) return null;
    if (n.isClickable() && label.contentEquals(n.getContentDescription() == null ? "" : n.getContentDescription())) return n;
    for (int i = 0; i < n.getChildCount(); i++) {
      AccessibilityNodeInfo match = tab(n.getChild(i), label);
      if (match != null) return match;
    }
    return null;
  }

  private void capture(UiAutomation automation, int tabIndex, String frame) throws Exception {
    Bitmap image = automation.takeScreenshot();
    if (image == null) throw new IllegalStateException("no display screenshot");
    try (FileOutputStream out = new FileOutputStream(new File(getTargetContext().getCacheDir(),
          "focus-" + tabIndex + "-" + frame + ".png"))) {
      if (!image.compress(Bitmap.CompressFormat.PNG, 100, out)) throw new IllegalStateException("PNG failed");
    } finally { image.recycle(); }
  }

  @Override public void onStart() {
    Bundle out = new Bundle();
    try {
      UiAutomation automation = getUiAutomation(UiAutomation.FLAG_DONT_SUPPRESS_ACCESSIBILITY_SERVICES);
      if (automation == null) throw new IllegalStateException("UiAutomation unavailable");
      StringBuilder observations = new StringBuilder();
      for (int i = 0; i < TABS.length; i++) {
        String title = TABS[i];
        AccessibilityNodeInfo node = tab(automation.getRootInActiveWindow(), title);
        if (node == null) throw new IllegalStateException("target tab unavailable: " + title);
        boolean selected = node.isSelected();
        boolean requested = node.performAction(AccessibilityNodeInfo.ACTION_ACCESSIBILITY_FOCUS);
        SystemClock.sleep(130);
        AccessibilityNodeInfo root = automation.getRootInActiveWindow();
        AccessibilityNodeInfo focus = root == null ? null : root.findFocus(AccessibilityNodeInfo.FOCUS_ACCESSIBILITY);
        boolean focused = focus != null && EXPO.contentEquals(focus.getPackageName())
          && focus.getContentDescription() != null && title.contentEquals(focus.getContentDescription());
        observations.append(i).append(": ").append(title).append(" selected=").append(selected)
          .append(" requested=").append(requested).append(" focused=").append(focused).append('\n');
        out.putString("observations", observations.toString());
        capture(automation, i, "a");
        SystemClock.sleep(270);
        capture(automation, i, "b");
        if (!focused) throw new IllegalStateException("accessibility focus did not reach " + title);
        SystemClock.sleep(280);
      }
      out.putString("status", "FOCUS_OBSERVED_REVIEW_TALKBACK_OVERLAY");
      finish(Activity.RESULT_OK, out);
    } catch (Exception ex) {
      out.putString("status", "BLOCKED");
      out.putString("reason", ex.toString());
      finish(Activity.RESULT_CANCELED, out);
    }
  }
}
