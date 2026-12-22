// Loaded on every page. Each feature does nothing on pages without its elements.
import { setupTheme } from './site/theme.mjs';
import { setupSearch } from './site/search.mjs';
import { setupCodeCopy, setupCopyButtons } from './site/copy.mjs';
import { setupImageViewer } from './site/image-viewer.mjs';
import { setupMarginCaptions } from './site/margin-captions.mjs';
import { setupPreview } from './site/preview.mjs';
import { setupHeadingAnchors } from './site/heading-anchors.mjs';
import { setupBackLink } from './site/back-link.mjs';
import { setupArchiveFilter } from './site/archive-filter.mjs';
import { setupPageJump } from './site/page-jump.mjs';
import { setupToc } from './site/toc.mjs';

setupTheme();
setupSearch();
setupCodeCopy();
setupCopyButtons();
setupImageViewer();
setupMarginCaptions();
setupPreview();
setupHeadingAnchors();
setupBackLink();
setupArchiveFilter();
setupPageJump();
setupToc();
