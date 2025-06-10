// public/commonTest.js
(function() {
    document.addEventListener('DOMContentLoaded', function() {
        const root = document.createElement('div');
        root.className = 'app-container';

        // Sidebar
        const sidebar = document.createElement('aside');
        sidebar.className = 'sidebar';
        sidebar.innerHTML = `
      <div class="logo mb-lg"><h2>Logo</h2></div>
      <ul class="nav-list">
        <li><a href="#" class="active">Home</a></li>
        <li><a href="#">Users</a></li>
        <li><a href="#">Courses</a></li>
        <li><a href="#">Apps</a></li>
        <li><a href="#">Requests</a></li>
        <li><a href="#">Logout</a></li>
      </ul>
    `;

        // Main
        const main = document.createElement('main');
        main.className = 'main-content';
        main.innerHTML = `
      <header class="page-header"><h1>common.css Test Page</h1></header>
      <section class="mb-lg">
        <h3 class="mb-sm">Buttons</h3>
        <button class="btn mr-sm">Primary</button>
        <button class="btn-secondary">Secondary</button>
      </section>
      <section class="mb-lg">
        <h3 class="mb-sm">Forms</h3>
        <div class="form-group">
          <label class="form-label">Email</label>
          <input type="email" class="form-control" placeholder="you@ubc.ca"/>
        </div>
        <div class="form-group">
          <label class="form-label">Password</label>
          <input type="password" class="form-control"/>
        </div>
        <div class="checkbox-group">
          <input type="checkbox" id="cbA"/><label for="cbA">Option A</label>
        </div>
        <div class="checkbox-group">
          <input type="checkbox" id="cbB"/><label for="cbB">Option B</label>
        </div>
      </section>
      <section class="mb-lg">
        <h3 class="mb-sm">Table</h3>
        <table class="table">
          <thead><tr><th>ID</th><th>Name</th><th>Action</th></tr></thead>
          <tbody>
            <tr><td>1</td><td>Alice</td><td><button class="btn-secondary">Edit</button></td></tr>
            <tr><td>2</td><td>Bob</td><td><button class="btn-secondary">Delete</button></td></tr>
          </tbody>
        </table>
      </section>
      <section class="mb-lg">
        <h3 class="mb-sm">Alerts</h3>
        <div class="alert alert-info">Info alert</div>
        <div class="alert alert-success">Success alert</div>
        <div class="alert alert-warning">Warning alert</div>
        <div class="alert alert-error">Error alert</div>
      </section>
      <section class="mb-lg">
        <h3 class="mb-sm">Utilities</h3>
        <div class="p-md mb-md">Padding &amp; margin utilities</div>
        <p class="text-center">Centered text</p>
      </section>
    `;

        root.appendChild(sidebar);
        root.appendChild(main);
        document.body.appendChild(root);
    });
})();