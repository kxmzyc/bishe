<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的二手书交易系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的二手书交易系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统用户表，存储买家、卖家和管理员的基础账号信息<span>sys_user</span></li>
        <li>用户收货地址表，存储用户下单时可选择的配送地址<span>user_address</span></li>
        <li>图书分类表，支持一级和二级分类，用于二手书检索和发布归类<span>book_category</span></li>
        <li>二手书商品表，存储用户发布出售的图书基础信息和交易状态<span>book</span></li>
        <li>图书图片表，存储二手书封面和详情实拍图片<span>book_image</span></li>
        <li>图书收藏表，记录用户关注或收藏的二手书<span>favorite</span></li>
        <li>购物车明细表，存储用户临时选择但尚未下单的二手书<span>cart_item</span></li>
        <li>交易订单表，记录买家向卖家购买二手书形成的订单主信息<span>trade_order</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
