// Loaded on every page. Each feature does nothing on pages without its elements.
import { setupTheme } from './site/theme.mjs';
import { setupFocus } from './site/focus.mjs';
import { setupLearning } from './site/learning.mjs';
import { setupCodeCopy, setupCopyButtons } from './site/copy.mjs';
import { setupImageViewer } from './site/image-viewer.mjs';
import { setupHeadingAnchors } from './site/heading-anchors.mjs';
import { setupBackLink } from './site/back-link.mjs';
import { setupArchiveFilter } from './site/archive-filter.mjs';
import { setupPageJump } from './site/page-jump.mjs';
import { setupSearchKey } from './site/search-key.mjs';
import { setupToc } from './site/toc.mjs';

setupTheme();
setupFocus();
setupLearning();
setupCodeCopy();
setupCopyButtons();
setupImageViewer();
setupHeadingAnchors();
setupBackLink();
setupArchiveFilter();
setupPageJump();
setupSearchKey();
setupToc();
