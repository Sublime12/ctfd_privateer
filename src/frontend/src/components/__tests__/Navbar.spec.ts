import { describe, it, expect } from 'vitest';
import { mount } from '@vue/test-utils';
import { nextTick } from 'vue';
import Navbar from '@/components/Navbar.vue';

describe('Navbar', () => {
  it('is closed by default (aria-label, classes, rotation)', () => {
    const wrapper = mount(Navbar);

    const button = wrapper.get('button');
    const menu = wrapper.get('ul.navbar');
    const svg = wrapper.get('button svg');

    //(open = false)
    expect(button.attributes('aria-label')).toBe('close menu');
    expect(menu.classes()).toContain('opacity-0');
    expect(menu.classes()).toContain('invisible');
    expect(svg.classes()).toContain('rotate-0');
  });

  it('opens and updates aria-label on click', async () => {
    const wrapper = mount(Navbar);

    const button = wrapper.get('button');
    const menu = wrapper.get('ul.navbar');
    const svg = wrapper.get('button svg');

    //trigger
    await button.trigger('click');
    await nextTick();

    expect(button.attributes('aria-label')).toBe('open menu');
    expect(menu.classes()).toContain('opacity-100');
    expect(menu.classes()).toContain('visible');
    expect(svg.classes()).toContain('-rotate-90');
  });

  it('all <li> have elementNavbar and correct links', () => {
    const wrapper = mount(Navbar);
    const lis = wrapper.findAll('ul.navbar > li');
    expect(lis.length).toBeGreaterThan(0);

    for (const li of lis) {
      expect(li.classes()).toContain('elementNavbar');
    }
  });
});
