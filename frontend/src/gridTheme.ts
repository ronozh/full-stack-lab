// AG Grid's Theming API: start from the built-in "Quartz" theme and tweak a few params.
import { themeQuartz } from 'ag-grid-community';

export const gridTheme = themeQuartz.withParams({
  fontFamily: 'inherit',
  accentColor: '#3157d5', // same as --color-primary
  headerFontWeight: 600,
  borderRadius: 8,
  wrapperBorderRadius: 8,
});
