import { render, screen, within } from "@testing-library/react-native";
import { DefaultTheme, useLocalSearchParams } from "expo-router";
import { renderRouter } from "expo-router/testing-library";
import { Platform, StyleSheet, View } from "react-native";

import {
  circleId,
  createMockApi,
  makeDetail,
  makeDetailResponse,
  makeListResponse,
} from "../test-support/circles";
import { renderWithApi } from "../test-support/render";

import TabsLayout, {
  ANDROID_DEFAULT_TAB_ICONS,
  ANDROID_SELECTED_TAB_ICONS,
  TAB_BAR_ICONS,
  TAB_ICONS,
  TAB_ROUTES,
} from "../src/app/(tabs)/_layout";
import FavoritesScreen from "../src/app/(tabs)/favorites";
import HomeScreen from "../src/app/(tabs)/index";
import MyPageScreen from "../src/app/(tabs)/me";
import SearchScreen from "../src/app/(tabs)/search";
import { ROOT_STACK_ROUTES } from "../src/app/_layout";
import CircleDetailScreen from "../src/app/circles/[circleId]";

jest.mock("expo-router", () => {
  const actual = jest.requireActual("expo-router");

  return {
    ...actual,
    useLocalSearchParams: jest.fn(),
  };
});

// Jest resolves expo-symbols to its iOS implementation. While a test sets
// Platform.OS to "android", render the package's real Android implementation
// instead: a View holding a Material Symbols glyph Text, which ignores the
// accessibility props given to SymbolView.
jest.mock("expo-symbols", () => {
  const actual = jest.requireActual("expo-symbols");
  // The package exports map hides build/SymbolView.js, so load it by path.
  const android = jest.requireActual("../node_modules/expo-symbols/build/SymbolView.js");
  const { Platform: MockPlatform } = jest.requireActual("react-native");
  const { createElement: mockCreateElement } = jest.requireActual("react");

  return {
    ...actual,
    SymbolView: (props: object) =>
      mockCreateElement(
        MockPlatform.OS === "android" ? android.SymbolView : actual.SymbolView,
        props,
      ),
  };
});

// The Android SymbolView imports `./utils`, which Jest resolves to the iOS
// no-op. Give it the Android font helper so the glyph renders as on Android.
jest.mock("../node_modules/expo-symbols/build/utils.ios.js", () =>
  jest.requireActual("../node_modules/expo-symbols/build/utils.js"),
);

const mockUseLocalSearchParams = useLocalSearchParams as jest.Mock;

describe("mobile navigation shell", () => {
  it("defines the four formal tabs", () => {
    expect(TAB_ROUTES).toEqual([
      { name: "index", title: "ホーム" },
      { name: "search", title: "検索" },
      { name: "favorites", title: "お気に入り" },
      { name: "me", title: "マイページ" },
    ]);
  });

  it("gives every tab an outline icon and a selected icon", () => {
    expect(Object.keys(TAB_ICONS)).toEqual(TAB_ROUTES.map(({ name }) => name));
    expect(TAB_ICONS.index.default).toEqual({
      ios: "house",
      android: "home",
      web: "home",
    });
    expect(TAB_ICONS.search.default.ios).toBe("magnifyingglass");
    expect(TAB_ICONS.favorites.default.ios).toBe("heart");
    expect(TAB_ICONS.me.default.ios).toBe("person");
  });

  it("fills the selected tab icon on iOS where SF Symbols has a filled variant", () => {
    expect(TAB_ICONS.index.selected.ios).toBe("house.fill");
    expect(TAB_ICONS.favorites.selected.ios).toBe("heart.fill");
    expect(TAB_ICONS.me.selected.ios).toBe("person.fill");
    expect(TAB_ICONS.search.selected.ios).toBe("magnifyingglass");
  });

  it("keeps Circle detail above the tab group in the root stack", () => {
    expect(ROOT_STACK_ROUTES).toEqual({
      circleDetail: "circles/[circleId]",
      tabs: "(tabs)",
    });
  });

  it("renders the logged-out Home screen", async () => {
    const { api, listCircles } = createMockApi();
    listCircles.mockResolvedValue(makeListResponse({ items: [] }));
    const home = await renderWithApi(<HomeScreen />, api);
    expect(home.getByText("サークルを見つけよう")).toBeTruthy();
  });

  it("renders the logged-out Search screen", async () => {
    const { api, listCircles } = createMockApi();
    listCircles.mockResolvedValue(makeListResponse({ items: [] }));
    const search = await renderWithApi(<SearchScreen />, api);
    expect(search.getByText("サークルを検索")).toBeTruthy();
  });

  it("renders the login-required Favorites shell", async () => {
    const favorites = await render(<FavoritesScreen />);
    expect(
      favorites.getByText("お気に入りを見るにはログインが必要です。"),
    ).toBeTruthy();
  });

  it("renders the login-required My Page shell", async () => {
    const myPage = await render(<MyPageScreen />);
    expect(
      myPage.getByText(
        "マイページを使うにはログインまたは新規登録が必要です。",
      ),
    ).toBeTruthy();
  });

  it("loads the Circle named by the detail route parameter", async () => {
    mockUseLocalSearchParams.mockReturnValue({ circleId: circleId(1) });
    const { api, getCircle } = createMockApi();
    getCircle.mockResolvedValue(makeDetailResponse(makeDetail(1)));
    const detail = await renderWithApi(<CircleDetailScreen />, api);

    expect(await detail.findByText("テストサークル1")).toBeTruthy();
    expect(getCircle.mock.calls[0]?.[0]).toBe(circleId(1));
  });
});

const TAB_APP = {
  "(tabs)/_layout": TabsLayout,
  "(tabs)/index": () => <View />,
  "(tabs)/search": () => <View />,
  "(tabs)/favorites": () => <View />,
  "(tabs)/me": () => <View />,
};

const { androidSymbolToString } = jest.requireActual<{
  androidSymbolToString: (name: string) => string;
}>("../node_modules/expo-symbols/build/android/index.js");

type HostElement = ReturnType<typeof screen.getByTestId>;

const ANDROID_GLYPHS = {
  index: androidSymbolToString("home"),
  search: androidSymbolToString("search"),
  favorites: androidSymbolToString("favorite"),
  me: androidSymbolToString("person"),
};

function symbolIn(wrapper: HostElement) {
  const [symbol] = wrapper.children;

  if (typeof symbol === "string" || symbol === undefined) {
    throw new Error("the tab icon wrapper has no symbol");
  }

  return symbol;
}

function expectDecorative(wrapper: HostElement) {
  expect(wrapper.props).toMatchObject({
    accessibilityElementsHidden: true,
    accessible: false,
    collapsable: false,
    importantForAccessibility: "no-hide-descendants",
  });
}

describe("bottom tab icons in the real tab bar", () => {
  afterEach(() => {
    jest.restoreAllMocks();
    jest.useRealTimers();
  });

  it("connects an outline and a selected icon to each of the four tabs", async () => {
    await renderRouter(TAB_APP);

    TAB_ROUTES.forEach(({ name, title }, index) => {
      const tab = screen.getByRole("button", {
        name: `${title}, tab, ${index + 1} of ${TAB_ROUTES.length}`,
      });

      expect(within(tab).getByText(title)).toBeOnTheScreen();

      for (const variant of ["default", "selected"] as const) {
        const wrapper = within(tab).getByTestId(`tab-icon-${name}-${variant}`, {
          includeHiddenElements: true,
        });

        expect(symbolIn(wrapper).props.name).toBe(TAB_ICONS[name][variant].ios);
      }
    });
  });

  it.each(TAB_ROUTES.map(({ name }) => name))(
    "switches the %s icon with focus and passes on color and size",
    async (name) => {
      const TabIcon = TAB_BAR_ICONS[name];

      for (const focused of [false, true]) {
        const variant = focused ? "selected" : "default";
        await render(<TabIcon color="#123456" focused={focused} size={21} />);

        const wrapper = screen.getByTestId(`tab-icon-${name}-${variant}`, {
          includeHiddenElements: true,
        });
        expectDecorative(wrapper);
        expect(symbolIn(wrapper).props).toMatchObject({
          name: TAB_ICONS[name][variant].ios,
          size: 21,
          tintColor: "#123456",
        });
      }
    },
  );

  it("uses the expected iOS variants for unselected and selected tabs", () => {
    const names = TAB_ROUTES.map(({ name }) => [
      TAB_ICONS[name].default.ios,
      TAB_ICONS[name].selected.ios,
    ]);

    expect(names).toEqual([
      ["house", "house.fill"],
      ["magnifyingglass", "magnifyingglass"],
      ["heart", "heart.fill"],
      ["person", "person.fill"],
    ]);
  });

  it("draws Android tab icons as images, leaving each tab's label as its only text", async () => {
    // Babel inlines process.env.EXPO_OS, so the tab bar keeps its iOS
    // accessibilityLabel here; the Android label is checked on an Emulator.
    jest.replaceProperty(Platform, "OS", "android");
    await renderRouter(TAB_APP);

    for (const { name, title } of TAB_ROUTES) {
      // No Material Symbols font glyph Text in either icon layer, hidden or not:
      // Android copies a tab's text into the selected-state announcement.
      expect(screen.queryAllByText(ANDROID_GLYPHS[name], { includeHiddenElements: true })).toHaveLength(0);

      const [tab] = screen
        .getAllByRole("button")
        .filter((button) => within(button).queryByText(title) !== null);
      expect(tab.props.accessibilityState).toEqual({ selected: name === "index" });
      expect(
        within(tab)
          .getAllByText(/.+/u, { includeHiddenElements: true })
          .map((text) => text.props.children),
      ).toEqual([title]);

      for (const variant of ["default", "selected"] as const) {
        const wrapper = within(tab).getByTestId(`tab-icon-${name}-${variant}`, {
          includeHiddenElements: true,
        });
        expectDecorative(wrapper);
        const [shown, other] =
          variant === "default"
            ? (["android-default-tab-image", "android-selected-tab-image"] as const)
            : (["android-selected-tab-image", "android-default-tab-image"] as const);
        expect(within(wrapper).getByTestId(shown, { includeHiddenElements: true }).props.source).toBe(
          (variant === "default" ? ANDROID_DEFAULT_TAB_ICONS : ANDROID_SELECTED_TAB_ICONS)[name],
        );
        expect(within(wrapper).queryByTestId(other, { includeHiddenElements: true })).toBeNull();
      }
    }
  });

  it("uses the Android outline or selected asset with the tab's color and size", async () => {
    jest.replaceProperty(Platform, "OS", "android");

    for (const { name } of TAB_ROUTES) {
      const TabIcon = TAB_BAR_ICONS[name];

      for (const focused of [false, true]) {
        await render(<TabIcon color="#654321" focused={focused} size={24} />);

        const wrapper = screen.getByTestId(`tab-icon-${name}-${focused ? "selected" : "default"}`, {
          includeHiddenElements: true,
        });
        expectDecorative(wrapper);
        const image = within(wrapper).getByTestId(
          focused ? "android-selected-tab-image" : "android-default-tab-image",
          { includeHiddenElements: true },
        );
        expect(image.props.source).toBe(
          (focused ? ANDROID_SELECTED_TAB_ICONS : ANDROID_DEFAULT_TAB_ICONS)[name],
        );
        expect(StyleSheet.flatten(image.props.style)).toMatchObject({
          width: 24, height: 24, tintColor: "#654321",
        });
        expect(within(wrapper).queryByText(ANDROID_GLYPHS[name], { includeHiddenElements: true })).toBeNull();
      }
    }
  });

  it("names each Android tab once: the tab carries the name and its visible label is left out", async () => {
    jest.replaceProperty(Platform, "OS", "android");
    await renderRouter(TAB_APP);

    for (const { name, title } of TAB_ROUTES) {
      const tab = screen.getByRole("button", { name: title });
      expect(tab.props.accessibilityState).toEqual({ selected: name === "index" });

      const label = within(tab).getByText(title);
      expect(label).toBeOnTheScreen();
      expect(label.props).toMatchObject({ accessible: false, importantForAccessibility: "no" });
      // Same size and font as React Navigation's default below-icon label.
      expect(StyleSheet.flatten(label.props.style)).toMatchObject({
        ...DefaultTheme.fonts.medium,
        fontSize: 10,
        textAlign: "center",
      });
      expect(label.props.allowFontScaling).toBeUndefined();
    }
  });

  it("keeps the default iOS tab label and accessibility name", async () => {
    await renderRouter(TAB_APP);

    TAB_ROUTES.forEach(({ title }, index) => {
      const tab = screen.getByRole("button", {
        name: `${title}, tab, ${index + 1} of ${TAB_ROUTES.length}`,
      });
      const label = within(tab).getByText(title);
      expect(label.props.accessible).toBeUndefined();
      expect(label.props.importantForAccessibility).toBeUndefined();
    });
  });

  it("ships a distinct outline and selected Android asset for every tab", () => {
    for (const { name } of TAB_ROUTES) {
      expect(ANDROID_DEFAULT_TAB_ICONS[name]).toBeDefined();
      expect(ANDROID_DEFAULT_TAB_ICONS[name]).not.toBe(ANDROID_SELECTED_TAB_ICONS[name]);
    }
  });
});
