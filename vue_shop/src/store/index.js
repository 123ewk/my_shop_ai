import { createStore } from 'vuex'

export default createStore({
  state: {
    user: null,
    level: null,
    token: null,
    expandedMenus: [],
    menuList: []
  },
  getters: {
    isLoggedIn: state => !!state.token,
    userLevel: state => state.level,
    isAdmin: state => state.level === 0,
    isReadonly: state => state.level === 1,
    isNoPermission: state => state.level !== 0 && state.level !== 1,
    canWrite: state => state.level === 0,
    canRead: state => state.level === 0 || state.level === 1,
    user: state => state.user,
    expandedMenus: state => state.expandedMenus,
    menuList: state => state.menuList
  },
  mutations: {
    SET_USER(state, { user, level, token }) {
      state.user = user
      state.level = level
      state.token = token
    },
    CLEAR_USER(state) {
      state.user = null
      state.level = null
      state.token = null
      state.expandedMenus = []
      state.menuList = []
    },
    TOGGLE_MENU(state, menuId) {
      const index = state.expandedMenus.indexOf(menuId)
      if (index > -1) {
        state.expandedMenus.splice(index, 1)
      } else {
        state.expandedMenus.push(menuId)
      }
    },
    SET_EXPANDED_MENUS(state, menuIds) {
      state.expandedMenus = menuIds
    },
    SET_MENU_LIST(state, menuList) {
      state.menuList = menuList
    },
    EXPAND_MENU_BY_PATH(state, path) {
      state.menuList.forEach(menu => {
        if (menu.children && menu.children.some(child => child.path === path)) {
          if (!state.expandedMenus.includes(menu.id)) {
            state.expandedMenus.push(menu.id)
          }
        }
      })
    }
  },
  actions: {
    login({ commit }, { user, level, token }) {
      commit('SET_USER', { user, level, token })
    },
    logout({ commit }) {
      commit('CLEAR_USER')
    },
    setUser({ commit, state }, user) {
      commit('SET_USER', { user, level: user.level, token: state.token })
    },
    initAuth({ commit }) {
      const token = localStorage.getItem('token')
      const level = localStorage.getItem('level')
      const userStr = localStorage.getItem('user')
      
      if (token && level && userStr) {
        try {
          const user = JSON.parse(userStr)
          commit('SET_USER', { user, level: parseInt(level), token })
        } catch (e) {
          commit('CLEAR_USER')
        }
      }
    },
    toggleMenu({ commit }, menuId) {
      commit('TOGGLE_MENU', menuId)
    },
    setMenuList({ commit }, menuList) {
      commit('SET_MENU_LIST', menuList)
    },
    expandMenuByPath({ commit }, path) {
      commit('EXPAND_MENU_BY_PATH', path)
    }
  },
  modules: {
  }
})
