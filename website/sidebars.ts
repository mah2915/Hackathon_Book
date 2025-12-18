import type {SidebarsConfig} from '@docusaurus/plugin-content-docs';

const sidebars: SidebarsConfig = {
  textbookSidebar: [
    {
      type: 'doc',
      id: 'intro',
      label: 'Introduction',
    },
    {
      type: 'category',
      label: 'Chapters',
      collapsed: false,
      items: [
        {
          type: 'doc',
          id: 'chapters/chapter-1',
          label: '1. Foundations of Physical AI',
        },
        {
          type: 'doc',
          id: 'chapters/chapter-2',
          label: '2. Humanoid Robot Anatomy',
        },
        {
          type: 'doc',
          id: 'chapters/chapter-3',
          label: '3. Perception and Sensing',
        },
        {
          type: 'doc',
          id: 'chapters/chapter-4',
          label: '4. Motion Planning & Control',
        },
        {
          type: 'doc',
          id: 'chapters/chapter-5',
          label: '5. Human-Robot Interaction',
        },
        {
          type: 'doc',
          id: 'chapters/chapter-6',
          label: '6. Applications & Future',
        },
      ],
    },
  ],
};

export default sidebars;
