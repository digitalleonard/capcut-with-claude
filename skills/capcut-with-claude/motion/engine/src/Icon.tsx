import {createContext, useContext} from 'react';
// editor.py puts only the icons a storyboard uses into the props, so the bundle stays small.
export const Icons = createContext<Record<string, {body: string; w: number; h: number}>>({});
export const Glyph = ({name, size, color}: {name: string; size: number; color: string}) => {
  const i = useContext(Icons)[name]; if (!i) return null;
  return <svg width={size} height={size} viewBox={`0 0 ${i.w} ${i.h}`} style={{color, flexShrink: 0}} dangerouslySetInnerHTML={{__html: i.body}} />;
};
