import { Component } from 'valdi_core/src/Component';
import { keep, want } from 'planner/src/Planner';
import { FrameStore } from './store';

const SLICES = 32;
const SHOWN = 16;

/**
 * @ViewModel
 * @ExportModel
 */
export interface AppViewModel {}

/**
 * @Context
 * @ExportModel
 */
export interface AppComponentContext {}

/**
 * A call from TypeScript into the Rust module, and our JavaScript store, made CommonJS, keeping what it is asked to.
 * @Component
 * @ExportModel
 */
export class App extends Component<AppViewModel, AppComponentContext> {
  private line = '';

  onCreate(): void {
    try {
      const order = want(SHOWN, SLICES);
      const store = new FrameStore({ arrived: () => {}, budget: 4, frames: SLICES });
      store.near = SHOWN;
      order.forEach((i) => store.put(i, { slice: i }));
      this.line = `Rust want ${order.slice(0, 6).join(',')}; the JavaScript store holds ${[...store.keys()].sort((a, b) => a - b).join(',')}`;
    } catch (e) {
      this.line = `failed: ${e}`;
    }
    console.log(`valdi-trial: ${this.line}`);
    try {
      keep(this.line);
    } catch (e) {
      console.log(`valdi-trial: not kept: ${e}`);
    }
  }

  onRender(): void {
    <view backgroundColor='white' justifyContent='center' padding={20}>
      <label value={this.line} numberOfLines={0} />
    </view>;
  }
}
