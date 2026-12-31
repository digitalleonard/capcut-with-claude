import {Composition} from 'remotion';
import {Main} from './Main';
import {Thumb} from './Thumb';
import type {Board} from './types';

const empty: Board = {format: '16:9', fps: 30, duration: 2, look: 'clean', scenes: [], sfx: [], words: []};

export const Root = () => (<>
  <Composition id="Thumb" component={Thumb as any} width={1280} height={720} fps={30} durationInFrames={1} defaultProps={{thumb: {}} as any} />
  <Composition
    id="Main"
    component={Main as any}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={60}
    defaultProps={empty as any}
    calculateMetadata={({props}: any) => {
      const [w, h] = props.format === '9:16' ? [1080, 1920] : props.format === '1:1' ? [1080, 1080] : [1920, 1080];
      const fps = props.fps ?? 30;
      return {width: w, height: h, fps, durationInFrames: Math.max(1, Math.round(props.duration * fps))};
    }}
  />
</>);
