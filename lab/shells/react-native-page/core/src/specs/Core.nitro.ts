import type { HybridObject } from "react-native-nitro-modules";

/** Every string answer is JSON, `{"error": …}` on failure. Addresses are user-space pointers, below 2^53. */
export interface Core extends HybridObject<{ ios: "c++"; android: "c++" }> {
  open(url: string, cert: string, metadata: string, mutant: string): string;
  want(order: string): string;
  events(waitMs: number): string;
  frame(index: number): ArrayBuffer | undefined;
  address(pixels: ArrayBuffer): number;
  heldAddress(index: number): number;
  xxh3(pixels: ArrayBuffer): string;
  write(name: string, text: string): string;
}
