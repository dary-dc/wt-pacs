import { StatefulComponent } from 'valdi_core/src/Component';
import { Style } from 'valdi_core/src/Style';
import { TouchEvent, TouchEventState } from 'valdi_tsx/src/GestureEvents';
import { Label, View } from 'valdi_tsx/src/NativeTemplateElements';

const SLICES = 32;
const SLIDER_WIDTH = 300;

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

interface State {
  shown: boolean;
  landscape: boolean;
  slice: number;
}

/**
 * @Component
 * @ExportModel
 */
export class App extends StatefulComponent<AppViewModel, AppComponentContext> {
  state: State = { shown: true, landscape: false, slice: 0 };

  onRender(): void {
    <view style={styles.main}>
      <view flexDirection='row' justifyContent='space-between' width={SLIDER_WIDTH}>
        <view style={styles.button} accessibilityId='toggle' onTap={() => this.toggle()}>
          <label style={styles.text} value={this.state.shown ? 'Remove' : 'Add'} />
        </view>
        <view style={styles.button} accessibilityId='rotate' onTap={() => this.rotate()}>
          <label style={styles.text} value='Rotate' />
        </view>
      </view>
      <view style={styles.slider} accessibilityId='slider' onTouch={(e: TouchEvent) => this.slide(e)}>
        <label style={styles.track} value='drag' />
        <view style={styles.thumb} left={(this.state.slice / (SLICES - 1)) * (SLIDER_WIDTH - 24)} />
      </view>
      <label style={styles.text} value={`slice ${this.state.slice}`} />
      {this.renderPainter()}
    </view>;
  }

  private renderPainter(): void {
    if (!this.state.shown) return;
    <custom-view
      androidClass='com.wtpacs.valditrial.PainterView'
      iosClass='SCValdiTrialView'
      accessibilityId='painter'
      width={SLIDER_WIDTH}
      height={SLIDER_WIDTH}
      slice={this.state.slice}
      landscape={this.state.landscape}
    />;
  }

  private slide(e: TouchEvent): void {
    const slice = Math.max(0, Math.min(SLICES - 1, Math.floor((e.x / SLIDER_WIDTH) * SLICES)));
    if (e.state === TouchEventState.Started || slice !== this.state.slice) {
      console.log(`valdi-trial: slider ${e.state} x=${e.x.toFixed(1)} slice=${slice}`);
    }
    if (slice !== this.state.slice) this.setState({ slice });
  }

  private toggle(): void {
    console.log(`valdi-trial: toggle to ${!this.state.shown}`);
    this.setState({ shown: !this.state.shown });
  }

  private rotate(): void {
    console.log(`valdi-trial: rotate to ${!this.state.landscape}`);
    this.setState({ landscape: !this.state.landscape });
  }
}

const styles = {
  main: new Style<View>({ backgroundColor: 'white', alignItems: 'center', paddingTop: 60 }),
  button: new Style<View>({ backgroundColor: '#dddddd', padding: 12, borderRadius: 8 }),
  text: new Style<Label>({ color: 'black', margin: 8 }),
  slider: new Style<View>({ width: SLIDER_WIDTH, height: 48, backgroundColor: '#eeeeee', marginTop: 16 }),
  track: new Style<Label>({ width: '100%', height: '100%', color: '#888888', textAlign: 'center' }),
  thumb: new Style<View>({ position: 'absolute', top: 12, width: 24, height: 24, borderRadius: 12, backgroundColor: '#3366cc' }),
};
