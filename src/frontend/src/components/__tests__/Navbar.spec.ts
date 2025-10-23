import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import Navbar from '@/components/Navbar.vue'

describe('Navbar', () => {
  it('renders properly', () => {
    const wrapper = mount(Navbar, { props: {} })
    expect(wrapper.text()).toContain('Privateer')
  })
})