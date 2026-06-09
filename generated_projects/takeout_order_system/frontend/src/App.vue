<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的外卖点餐系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的外卖点餐系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统用户表，统一存储顾客、商家管理员、配送员和系统管理员账号信息<span>sys_user</span></li>
        <li>用户收货地址表，存储顾客下单时可选择的配送地址<span>user_address</span></li>
        <li>店铺表，存储外卖商家基础信息、营业状态和配送配置<span>shop</span></li>
        <li>菜品分类表，存储店铺下的菜品分类信息<span>dish_category</span></li>
        <li>菜品表，存储店铺可售卖菜品、价格、库存和上下架状态<span>dish</span></li>
        <li>购物车表，存储顾客临时选择的菜品和数量<span>shopping_cart</span></li>
        <li>订单主表，存储订单状态、金额、收货信息和支付概要<span>order_info</span></li>
        <li>订单明细表，存储订单包含的菜品快照、数量和小计金额<span>order_item</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
