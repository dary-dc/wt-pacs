// One screen, our page: docs/app/evidence/shell-react-native.md §6.
import React from "react";
import { AppRegistry, requireNativeComponent } from "react-native";
import { name } from "./app.json";

const OurPage = requireNativeComponent("OurPage");

AppRegistry.registerComponent(name, () => () => <OurPage style={{ flex: 1 }} />);
