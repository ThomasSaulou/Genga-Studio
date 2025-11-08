import { ref, onUnmounted } from 'vue'

export function useSSE(url, onMessage, onError = null) {
  const eventSource = ref(null)
  const isConnected = ref(false)
  const error = ref(null)

  const connect = () => {
    try {
      eventSource.value = new EventSource(url)
      
      eventSource.value.onopen = () => {
        isConnected.value = true
        error.value = null
      }
      
      eventSource.value.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          onMessage(data, event.type)
        } catch (e) {
          console.error('Error parsing SSE data:', e)
        }
      }
      
      eventSource.value.onerror = (err) => {
        isConnected.value = false
        error.value = err
        if (onError) {
          onError(err)
        }
        disconnect()
      }
      
      // Listen for custom events
      eventSource.value.addEventListener('update', (event) => {
        try {
          const data = JSON.parse(event.data)
          onMessage(data, 'update')
        } catch (e) {
          console.error('Error parsing update event:', e)
        }
      })
      
      eventSource.value.addEventListener('complete', (event) => {
        try {
          const data = JSON.parse(event.data)
          onMessage(data, 'complete')
          disconnect()
        } catch (e) {
          console.error('Error parsing complete event:', e)
        }
      })
      
      eventSource.value.addEventListener('campaigns', (event) => {
        try {
          const data = JSON.parse(event.data)
          onMessage(data, 'campaigns')
        } catch (e) {
          console.error('Error parsing campaigns event:', e)
        }
      })
      
    } catch (e) {
      error.value = e
      console.error('Error creating EventSource:', e)
    }
  }
  
  const disconnect = () => {
    if (eventSource.value) {
      eventSource.value.close()
      eventSource.value = null
      isConnected.value = false
    }
  }
  
  // Auto cleanup on component unmount
  onUnmounted(() => {
    disconnect()
  })
  
  return {
    connect,
    disconnect,
    isConnected,
    error
  }
}

