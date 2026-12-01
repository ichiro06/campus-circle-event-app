import { Tabs } from "expo-router";
import { SymbolView, type SymbolViewProps } from "expo-symbols";
import { Image, Platform, View, type ColorValue, type ImageSourcePropType } from "react-native";

export const TAB_ROUTES = [
  { name: "index", title: "ホーム" },
  { name: "search", title: "検索" },
  { name: "favorites", title: "お気に入り" },
  { name: "me", title: "マイページ" },
] as const;

type TabRouteName = (typeof TAB_ROUTES)[number]["name"];

/**
 * Tab icons from each platform's own symbol set: SF Symbols on iOS (Apple HIG)
 * and Material Symbols on Android (Material Design 3). DEC-070.
 *
 * Unselected tabs use the outline icon. On iOS the selected tab switches to the
 * filled variant where SF Symbols has one; `magnifyingglass` has none. On
 * Android both states are small local Material Symbols Outlined images with the
 * same view box (see ANDROID_DEFAULT_TAB_ICONS), so the tab never contains the
 * font glyph Text that the Android SymbolView would draw.
 */
export const TAB_ICONS = {
  index: {
    default: { ios: "house", android: "home", web: "home" },
    selected: { ios: "house.fill", android: "home", web: "home" },
  },
  search: {
    default: { ios: "magnifyingglass", android: "search", web: "search" },
    selected: { ios: "magnifyingglass", android: "search", web: "search" },
  },
  favorites: {
    default: { ios: "heart", android: "favorite", web: "favorite" },
    selected: { ios: "heart.fill", android: "favorite", web: "favorite" },
  },
  me: {
    default: { ios: "person", android: "person", web: "person" },
    selected: { ios: "person.fill", android: "person", web: "person" },
  },
} as const satisfies Record<
  TabRouteName,
  Record<"default" | "selected", SymbolViewProps["name"]>
>;

// Android draws images rather than the expo-symbols font. The SymbolView's
// glyph is Text: Android's selected-state change copies a tab's text, glyph
// included, into the announcement TalkBack reads when the tab is selected.
// Images carry no text, so only the tab's label is announced.
export const ANDROID_DEFAULT_TAB_ICONS = {
  index: require("../../assets/tab-icons/android/home-outline.png"),
  search: require("../../assets/tab-icons/android/search-outline.png"),
  favorites: require("../../assets/tab-icons/android/favorite-outline.png"),
  me: require("../../assets/tab-icons/android/person-outline.png"),
} satisfies Record<TabRouteName, ImageSourcePropType>;

// Google's search symbol is identical with FILL=0 and FILL=1. Use its heavier
// weight when selected so selection is still visible without relying on color.
export const ANDROID_SELECTED_TAB_ICONS = {
  index: require("../../assets/tab-icons/android/home-filled.png"),
  search: require("../../assets/tab-icons/android/search-bold.png"),
  favorites: require("../../assets/tab-icons/android/favorite-filled.png"),
  me: require("../../assets/tab-icons/android/person-filled.png"),
} satisfies Record<TabRouteName, ImageSourcePropType>;

function createTabIcon(routeName: TabRouteName) {
  // The tab label already names the destination, so the icon stays decorative
  // and the screen reader announces the tab only once.
  //
  // The accessibility props sit on a plain View rather than on the icon itself,
  // because SymbolView does not pass them on. collapsable={false} keeps this
  // host View on Android so the setting is not optimised away. Only the icon
  // is hidden; the tab button keeps its role, label and selected state.
  function TabIcon({
    color,
    focused,
    size,
  }: {
    color: ColorValue;
    focused: boolean;
    size: number;
  }) {
    return (
      <View
        accessibilityElementsHidden
        accessible={false}
        collapsable={false}
        importantForAccessibility="no-hide-descendants"
        testID={`tab-icon-${routeName}-${focused ? "selected" : "default"}`}
      >
        {Platform.OS === "android" ? (
          <Image
            source={(focused ? ANDROID_SELECTED_TAB_ICONS : ANDROID_DEFAULT_TAB_ICONS)[routeName]}
            style={{ width: size, height: size, tintColor: color }}
            resizeMode="contain"
            testID={focused ? "android-selected-tab-image" : "android-default-tab-image"}
            resizeMethod="scale"
          />
        ) : (
          <SymbolView
            name={TAB_ICONS[routeName][focused ? "selected" : "default"]}
            size={size}
            tintColor={color}
          />
        )}
      </View>
    );
  }
  return TabIcon;
}

// Created once so the tab bar does not remount the icons on every render.
export const TAB_BAR_ICONS = {
  index: createTabIcon("index"),
  search: createTabIcon("search"),
  favorites: createTabIcon("favorites"),
  me: createTabIcon("me"),
} satisfies Record<TabRouteName, ReturnType<typeof createTabIcon>>;

export default function TabsLayout() {
  return (
    <Tabs
      screenOptions={{
        headerTitleAlign: "center",
        tabBarActiveTintColor: "#16775D",
      }}
    >
      <Tabs.Screen
        name={TAB_ROUTES[0].name}
        options={{
          tabBarIcon: TAB_BAR_ICONS[TAB_ROUTES[0].name],
          title: TAB_ROUTES[0].title,
        }}
      />
      <Tabs.Screen
        name={TAB_ROUTES[1].name}
        options={{
          tabBarIcon: TAB_BAR_ICONS[TAB_ROUTES[1].name],
          title: TAB_ROUTES[1].title,
        }}
      />
      <Tabs.Screen
        name={TAB_ROUTES[2].name}
        options={{
          tabBarIcon: TAB_BAR_ICONS[TAB_ROUTES[2].name],
          title: TAB_ROUTES[2].title,
        }}
      />
      <Tabs.Screen
        name={TAB_ROUTES[3].name}
        options={{
          tabBarIcon: TAB_BAR_ICONS[TAB_ROUTES[3].name],
          title: TAB_ROUTES[3].title,
        }}
      />
    </Tabs>
  );
}
