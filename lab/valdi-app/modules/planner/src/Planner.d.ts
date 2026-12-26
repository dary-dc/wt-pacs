/**
 * @ExportModule
 */

/** The `count` frames in the order they are wanted around `shown`: nearest first, the later first at equal distance. */
export const want: (shown: number, count: number) => number[];
