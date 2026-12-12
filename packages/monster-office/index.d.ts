import type { ForwardRefExoticComponent, HTMLAttributes, RefAttributes } from 'react';
import type { MonsterType } from './dist/monster-types.js';

export type { MonsterType };
export type MonsterState = 'default' | 'idle' | 'listening' | 'thinking' | 'reading' | 'working' | 'waiting' | 'celebrating' | 'turntable';

export interface MonsterOfficeProps extends HTMLAttributes<HTMLElement> {
  type?: MonsterType;
  state?: MonsterState;
  size?: number | string;
  paused?: boolean;
}

export const MonsterOffice: ForwardRefExoticComponent<MonsterOfficeProps & RefAttributes<HTMLElement>>;
