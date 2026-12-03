import {ref} from 'vue'

export function useCounter(start = 0) {
    const count = ref(start)
    function increment() {count.value++}
    function reset() {count.value = start}
    return { count, increment, reset }
}
