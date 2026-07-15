import { defineStore } from 'pinia'
const initial = () => { try { return JSON.parse(localStorage.getItem('localhub-posts')) || [] } catch { return [] } }
export const useBoardStore = defineStore('board', {
  state: () => ({ posts: initial() }),
  actions: {
    save() { localStorage.setItem('localhub-posts', JSON.stringify(this.posts)) },
    addPost(data) { this.posts.unshift({ ...data, id: Date.now(), views: 0, createdAt: new Date().toLocaleDateString('ko-KR') }); this.save(); return true },
    updatePost(id, data) { const post = this.posts.find((p) => p.id === id); if (!post || post.password !== data.password) { window.alert('비밀번호가 일치하지 않습니다.'); return false } Object.assign(post, { title: data.title, content: data.content }); this.save(); window.alert('게시글을 수정했습니다.'); return true },
    deletePost({ id, password }) { const post = this.posts.find((p) => p.id === id); if (!post || post.password !== password) { window.alert('비밀번호가 일치하지 않습니다.'); return false } this.posts = this.posts.filter((p) => p.id !== id); this.save(); return true },
  },
})
