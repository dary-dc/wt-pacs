import { NitroModules } from "react-native-nitro-modules";
import type { Core } from "./specs/Core.nitro";

export const createCore = () => NitroModules.createHybridObject<Core>("Core");
export type { Core };
