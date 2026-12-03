import { ref } from 'vue'

export function useFetch(url) {
    const data = ref(null)
    const loading = ref(true)
    const error = ref(null)

    fetch(url)
        .then(res => res.json())
        .then(json => data.value = json)
        .catch(e => { error.value = e.message })
        .finally(() => { loading.value = false })

    return { data, loading, error }
}