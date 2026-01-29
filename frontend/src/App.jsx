import React from 'react'
import BigScreenDashboard from './BigScreenDashboard' // 1. 引入我们刚才写好的大屏文件

function App() {
  return (
    // 2. 直接把大屏组件渲染出来，不加任何多余的边距
    <div className="w-full h-full">
      <BigScreenDashboard />
    </div>
  )
}

export default App